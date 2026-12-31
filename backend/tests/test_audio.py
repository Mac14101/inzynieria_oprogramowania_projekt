import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from fastapi.testclient import TestClient
from backend.app.audio import anonymize_audio_file, audio_duration
from backend.app.main import app
from backend.app.speech_redaction import _entity_results, detect_sensitive_intervals, intervals_for_words, redaction_filter


class SpeechRedactionTests(unittest.TestCase):
    def test_entities_and_numbers_are_mapped_to_time_and_merged(self):
        words = [(' Jan', 0.2, 0.5), (' Kowalski', 0.5, 0.9), (' 12345678901', 1.0, 1.5)]
        intervals = intervals_for_words(words, [{'start': 1, 'end': 13, 'entity_group': 'PER'}])
        self.assertEqual(len(intervals), 1)
        self.assertAlmostEqual(intervals[0][0], 0.05)
        self.assertAlmostEqual(intervals[0][1], 1.65)
        self.assertIn('volume=0', redaction_filter(intervals))

    def test_invalid_timestamps_rejected(self):
        with self.assertRaises(ValueError):
            intervals_for_words([(' Jan', 2, 1)], [])

    def test_spoken_digits_polish_and_english(self):
        for tokens in [
            'jeden dwa trzy cztery pięć sześć siedem osiem dziewięć'.split(),
            'one two three four five six seven eight nine'.split(),
        ]:
            words = [(' ' + token, i * .2, (i + 1) * .2) for i, token in enumerate(tokens)]
            self.assertEqual(len(intervals_for_words(words, [])), 1)
        self.assertEqual(intervals_for_words([(' trzy', 0, .2), (' koty', .2, .4)], []), [])

    def test_polish_form_of_address_masks_following_word(self):
        words = [(' A', 0, .2), (' więc', .2, .4), (' panno', .4, .7), (' Klementyno.', .7, 1.3)]
        intervals = intervals_for_words(words, [], language='pl')
        self.assertEqual(len(intervals), 1)
        self.assertAlmostEqual(intervals[0][0], .55)
        self.assertAlmostEqual(intervals[0][1], 1.45)
        self.assertEqual(intervals_for_words(words, [], language='en'), [])
        self.assertEqual(intervals_for_words([(' Pan', 0, .2), (' i', .2, .4), (' pani', .4, .7)], [], language='pl'), [])

    def test_ner_receives_overlapping_windows(self):
        words = [SimpleNamespace(word=f' słowo{i}', start=i * .2, end=(i + 1) * .2) for i in range(90)]
        asr = SimpleNamespace(transcribe=lambda *args, **kwargs: (
            [SimpleNamespace(words=words, text='tekst')], SimpleNamespace(language='pl')))
        class Ner:
            tokenizer = SimpleNamespace(model_max_length=512)
            def __init__(self):
                self.inputs = []
                self.tokenizer = self
            model_max_length = 512
            def __call__(self, text, **kwargs):
                if kwargs:
                    return {'input_ids': [1] * 100}
                self.inputs.append(text)
                return []
        ner = Ner()
        with patch('backend.app.speech_redaction._models', return_value=(asr, ner)):
            self.assertEqual(detect_sensitive_intervals(Path('recording.mp3')), [])
        self.assertEqual(len(ner.inputs), 4)
        self.assertIn('słowo50', ner.inputs[0])
        self.assertIn('słowo50', ner.inputs[2])

    def test_additional_polish_pass_only_adds_person_entities(self):
        class Ner:
            model_max_length = 512
            tokenizer = None
            def __init__(self):
                self.tokenizer = self
            def __call__(self, text, **kwargs):
                if kwargs:
                    return {'input_ids': [1]}
                if text == ' CELINA':
                    return [{'entity_group': 'PER', 'start': 1, 'end': 7},
                            {'entity_group': 'LOC', 'start': 1, 'end': 7}]
                return []
        ner = Ner()
        words = [(' celina', 1.0, 1.5)]
        entities = _entity_results(ner, ' celina', 'pl')
        self.assertEqual([entity['entity_group'] for entity in entities], ['PER'])
        self.assertEqual(len(intervals_for_words(words, entities)), 1)
        self.assertEqual(_entity_results(ner, ' celina', 'en'), [])
        self.assertEqual(_entity_results(ner, ' ß celina', 'pl'), [])

    def test_ner_token_overflow_fails(self):
        words = [SimpleNamespace(word=' tekst', start=0, end=1)]
        asr = SimpleNamespace(transcribe=lambda *args, **kwargs: (
            [SimpleNamespace(words=words, text='tekst')], SimpleNamespace(language='pl')))
        tokenizer = lambda *args, **kwargs: {'input_ids': [1, 2, 3]}
        tokenizer.model_max_length = 2
        ner = SimpleNamespace(tokenizer=tokenizer)
        with patch('backend.app.speech_redaction._models', return_value=(asr, ner)):
            with self.assertRaisesRegex(ValueError, 'za długi'):
                detect_sensitive_intervals(Path('recording.mp3'))

    def test_missing_models_fails_closed(self):
        with patch('backend.app.main.detect_sensitive_intervals', side_effect=RuntimeError('brak modeli')):
            response = TestClient(app).post('/api/video/blur', files={'file': ('a.mp3', b'a', 'audio/mpeg')},
                                            data={'blur_voice': 'true', 'redact_speech': 'true'})
        self.assertEqual(response.status_code, 503)

    def test_redaction_on_video_is_rejected(self):
        response = TestClient(app).post('/api/video/blur', files={'file': ('a.mp4', b'a', 'video/mp4')},
                                        data={'blur_plates': 'false', 'redact_speech': 'true'})
        self.assertEqual(response.status_code, 400)


@unittest.skipUnless(shutil.which('ffmpeg') and shutil.which('ffprobe'), 'FFmpeg wymagany')
class AudioIntegrationTests(unittest.TestCase):
    def test_48khz_audio_duration_and_silencing(self):
        with tempfile.TemporaryDirectory() as tmp:
            source, output = Path(tmp) / 'source.mp3', Path(tmp) / 'output.mp3'
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i',
                            'sine=frequency=440:sample_rate=48000:duration=2', str(source)], check=True)
            anonymize_audio_file(source, output, redaction=redaction_filter([(0.4, 1.4)]))
            self.assertLess(abs(audio_duration(source) - audio_duration(output)), 0.1)
            raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(output), '-f', 's16le', '-ac', '1',
                                  '-ar', '44100', '-'], check=True, capture_output=True).stdout
            import numpy as np
            samples = np.frombuffer(raw, dtype='<i2')
            self.assertLess(float(np.abs(samples[25000:45000].astype(float)).mean()), 10)
            self.assertGreater(float(np.abs(samples[65000:80000].astype(float)).mean()), 100)
