import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import cv2
from backend.app.video import frame_count, process_video, validate_frame_timing
from backend.app.vision import Box


class FixedDetector:
    def detect(self, frame):
        return [Box(10, 10, 40, 30)]


class DelayedDetector:
    def __init__(self):
        self.call_index = 0

    def detect(self, frame):
        self.call_index += 1
        if self.call_index == 4:
            return [Box(20, 20, 60, 45)]
        return []


@unittest.skipUnless(shutil.which('ffmpeg') and shutil.which('ffprobe'), 'FFmpeg wymagany')
class VideoTests(unittest.TestCase):
    def test_video_frames_audio_and_mask(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / 'source.mp4'
            output = Path(tmp) / 'output.mp4'
            subprocess.run(
                ['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', 'testsrc2=size=128x96:rate=5:duration=1',
                 '-f', 'lavfi', '-i', 'sine=frequency=440:duration=1', '-c:v', 'libx264', '-c:a', 'aac', str(source)],
                check=True,
            )
            process_video(source, output, [FixedDetector()])
            self.assertEqual(frame_count(source), frame_count(output))
            audio = subprocess.run(
                ['ffprobe', '-v', 'error', '-select_streams', 'a', '-show_entries', 'stream=codec_name',
                 '-of', 'csv=p=0', str(output)],
                capture_output=True, text=True, check=True,
            )
            self.assertIn('aac', audio.stdout)
            capture = cv2.VideoCapture(str(output))
            try:
                ok, frame = capture.read()
                self.assertTrue(ok)
                self.assertLess(float(frame[14:26, 14:36].std(axis=(0, 1)).max()), 15)
            finally:
                capture.release()

    def test_backward_propagation_masks_earlier_frames(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / 'source.mp4'
            output = Path(tmp) / 'output.mp4'
            subprocess.run(
                ['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', 'testsrc2=size=128x96:rate=5:duration=1',
                 '-c:v', 'libx264', str(source)],
                check=True,
            )
            process_video(source, output, [DelayedDetector()], lookahead_frames=5)
            capture = cv2.VideoCapture(str(output))
            try:
                ok, first_frame = capture.read()
                self.assertTrue(ok)
                self.assertLess(float(first_frame[22:42, 22:58].std(axis=(0, 1)).max()), 15)
            finally:
                capture.release()


class TimingAndLimitsTests(unittest.TestCase):
    def test_irregular_frames_are_rejected(self):
        data = {
            'streams': [{'avg_frame_rate': '25/1'}],
            'frames': [
                {'best_effort_timestamp_time': '0.0'},
                {'best_effort_timestamp_time': '0.04'},
                {'best_effort_timestamp_time': '0.12'},
            ],
        }
        with patch('backend.app.video.subprocess.run') as probe:
            probe.return_value.stdout = json.dumps(data)
            with self.assertRaisesRegex(ValueError, 'nieregularny'):
                validate_frame_timing(Path('video.mp4'))

    def test_rejects_video_longer_than_30_minutes(self):
        with (
            patch('backend.app.video.validate_frame_timing'),
            patch('backend.app.video.frame_count', return_value=25 * 1801),
            patch('backend.app.video.cv2.VideoCapture') as mock_cap,
        ):
            instance = mock_cap.return_value
            instance.isOpened.return_value = True
            instance.get.side_effect = lambda prop: 25.0 if prop == cv2.CAP_PROP_FPS else 1280
            with self.assertRaisesRegex(ValueError, '30 minut'):
                process_video(Path('long.mp4'), Path('out.mp4'), [])


if __name__ == '__main__':
    unittest.main()