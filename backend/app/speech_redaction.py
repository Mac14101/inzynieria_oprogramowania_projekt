"""Eksperymentalne wykrywanie danych w transkrypcji ze znacznikami czasu."""
import math
import os
import re
from functools import lru_cache
from pathlib import Path

_SPOKEN_DIGITS = {
    'zero', 'jeden', 'jedna', 'jedno', 'dwa', 'dwie', 'trzy', 'cztery',
    'pięć', 'sześć', 'siedem', 'osiem', 'dziewięć',
    'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine',
    'oh',
}

# Zachowawcza reguła dla zwrotów grzecznościowych; może wyciszać też
# pospolite słowa, np. „pani doktor”. Nie zastępuje rozpoznawania encji.
_POLISH_TITLE_NAME = re.compile(
    r'\b(?:pan|pani|panu|pana|panem|panno|panna|pannie)\s+'
    r'(?P<name>[^\W\d_]{3,}(?:[-’\'][^\W\d_]{2,})?)',
    re.IGNORECASE | re.UNICODE,
)


def _spoken_number_spans(text):
    """Sekwencje co najmniej siedmiu pojedynczo wypowiedzianych cyfr."""
    matches = list(re.finditer(r'[^\W\d_]+|\d', text, re.UNICODE))
    run = []
    for match in matches:
        token = match.group().casefold()
        separated = not run or re.fullmatch(r'[\s,.-]+', text[run[-1].end():match.start()])
        if (token in _SPOKEN_DIGITS or token.isdecimal()) and separated:
            run.append(match)
        else:
            if len(run) >= 7:
                yield run[0].start(), run[-1].end()
            run = [match] if token in _SPOKEN_DIGITS or token.isdecimal() else []
    if len(run) >= 7:
        yield run[0].start(), run[-1].end()


@lru_cache(maxsize=1)
def _models():
    asr_path = os.environ.get('ASR_MODEL_PATH')
    ner_path = os.environ.get('NER_MODEL_PATH')
    if not asr_path or not ner_path or not Path(asr_path).is_dir() or not Path(ner_path).is_dir():
        raise RuntimeError('Ustaw ASR_MODEL_PATH i NER_MODEL_PATH na lokalne katalogi modeli')
    try:
        from faster_whisper import WhisperModel
        from transformers import AutoModelForTokenClassification, AutoTokenizer, pipeline
    except ImportError as exc:
        raise RuntimeError('Zainstaluj zależności z backend/requirements-speech.txt') from exc
    try:
        asr = WhisperModel(asr_path, device='cpu', compute_type='int8', local_files_only=True)
        tokenizer = AutoTokenizer.from_pretrained(ner_path, local_files_only=True, use_fast=True)
        if not tokenizer.is_fast:
            raise RuntimeError('Model NER wymaga szybkiego tokenizera ze znacznikami pozycji')
        model = AutoModelForTokenClassification.from_pretrained(ner_path, local_files_only=True)
        ner = pipeline('token-classification', model=model, tokenizer=tokenizer,
                       aggregation_strategy='simple')
    except (OSError, ValueError) as exc:
        raise RuntimeError('Nie można załadować lokalnych modeli ASR/NER') from exc
    return asr, ner


def intervals_for_words(words, entities, padding=0.15, language=None):
    """Mapuje zakresy znaków encji na czas słów; nie zwraca transkrypcji."""
    text = ''.join(word[0] for word in words)
    offsets = []
    position = 0
    for token, start, end in words:
        if not math.isfinite(start) or not math.isfinite(end) or start < 0 or end <= start:
            raise ValueError('Nieprawidłowe znaczniki czasu transkrypcji')
        offsets.append((position, position + len(token), start, end))
        position += len(token)
    spans = [(int(e['start']), int(e['end'])) for e in entities
             if e.get('entity_group', '').upper() in {'PER', 'PERSON', 'LOC', 'LOCATION'}]
    # Wykrywa numery zapisane cyframi; liczby zapisane słownie mogą zostać pominięte.
    spans.extend((m.start(), m.end()) for m in re.finditer(r'(?<!\w)\+?\d[\d .-]{7,}\d(?!\w)', text))
    spans.extend((m.start(), m.end()) for m in re.finditer(r'[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}', text))
    spans.extend(_spoken_number_spans(text))
    if language == 'pl':
        spans.extend((m.start('name'), m.end('name')) for m in _POLISH_TITLE_NAME.finditer(text))
    intervals = []
    for left, right in spans:
        selected = [(s, e) for a, b, s, e in offsets if a < right and b > left]
        if selected:
            intervals.append((max(0.0, min(s for s, _ in selected) - padding),
                              max(e for _, e in selected) + padding))
    merged = []
    for start, end in sorted(intervals):
        if merged and start <= merged[-1][1]:
            merged[-1] = (merged[-1][0], max(end, merged[-1][1]))
        else:
            merged.append((start, end))
    return merged


def _entity_results(ner, text, language):
    """Dodatkowy przebieg dla polskiego, kiedy ASR pomija wielkie litery."""
    variants = [text]
    uppercase = text.upper()
    # Pozycje znaków NER muszą odpowiadać oryginalnej transkrypcji.
    if language == 'pl' and uppercase != text and all(len(char.upper()) == 1 for char in text):
        variants.append(uppercase)
    results = []
    for index, variant in enumerate(variants):
        tokens = ner.tokenizer(variant, truncation=False)['input_ids']
        if len(tokens) > ner.tokenizer.model_max_length:
            raise ValueError('Fragment transkrypcji jest za długi dla modelu NER')
        entities = ner(variant)
        if index:
            # Drugi przebieg służy wyłącznie wychwytywaniu osób; w próbach
            # oznaczenia lokalizacji pojawiały się też w zwykłych słowach.
            entities = [e for e in entities if e.get('entity_group', '').upper() in {'PER', 'PERSON'}]
        results.extend(entities)
    return results


def detect_sensitive_intervals(source: Path):
    asr, ner = _models()
    segments, info = asr.transcribe(str(source), word_timestamps=True, vad_filter=True)
    if info.language not in {'pl', 'en'}:
        raise ValueError('Rozpoznano język inny niż polski lub angielski')
    words = []
    for segment in segments:
        if not segment.words and segment.text.strip():
            raise ValueError('Brak znaczników czasu słów w transkrypcji')
        words.extend((w.word, w.start, w.end) for w in (segment.words or []))
    # Nakładanie okien chroni encje leżące na granicy dwóch fragmentów.
    result = []
    for i in range(0, len(words), 40):
        chunk = words[i:i + 60]
        text = ''.join(w[0] for w in chunk)
        result.extend(intervals_for_words(chunk, _entity_results(ner, text, info.language), language=info.language))
        if i + 60 >= len(words):
            break
    return result


def redaction_filter(intervals):
    return ','.join(f"volume=0:enable='between(t,{start:.3f},{end:.3f})'" for start, end in intervals)
