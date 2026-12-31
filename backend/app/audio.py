"""Pseudonimizacja warstwy dźwiękowej (modyfikacja barwy głosu) przez FFmpeg."""
import json
import subprocess
from pathlib import Path


def audio_duration(path: Path) -> float:
    result = subprocess.run(
        [
            'ffprobe', '-v', 'error',
            '-show_entries', 'format=duration',
            '-of', 'json', str(path),
        ],
        check=True, capture_output=True, text=True,
    )
    info = json.loads(result.stdout)
    try:
        duration = float(info['format']['duration'])
    except (KeyError, ValueError, TypeError) as exc:
        raise ValueError('Nie można ustalić czasu trwania pliku audio') from exc
    if duration <= 0:
        raise ValueError('Nieprawidłowy czas trwania pliku audio')
    return duration


def has_audio_stream(path: Path) -> bool:
    result = subprocess.run(
        [
            'ffprobe', '-v', 'error',
            '-select_streams', 'a',
            '-show_entries', 'stream=index',
            '-of', 'json', str(path),
        ],
        check=True, capture_output=True, text=True,
    )
    streams = json.loads(result.stdout).get('streams', [])
    return len(streams) > 0


def _build_voice_filter(pitch_factor: float = 0.78) -> str:
    if not 0.5 <= pitch_factor <= 1.5:
        raise ValueError('Współczynnik zmiany tonu musi mieścić się w zakresie 0.5–1.5')
    tempo_compensation = 1.0 / pitch_factor
    return (
        f'aresample=44100,asetrate=44100*{pitch_factor:.4f},'
        f'aresample=44100,'
        f'atempo={tempo_compensation:.4f},'
        f'highpass=f=120,'
        f'lowpass=f=4500'
    )


def anonymize_audio_file(source: Path, destination: Path, pitch_factor: float = 0.78, redaction='') -> None:
    duration = audio_duration(source)
    if duration > 1800:
        raise ValueError('Maksymalna długość nagrania wynosi 30 minut')

    audio_filter = ','.join(filter(None, [redaction, _build_voice_filter(pitch_factor)]))
    subprocess.run(
        [
            'ffmpeg', '-v', 'error', '-y',
            '-i', str(source),
            '-vn',
            '-af', audio_filter,
            '-c:a', 'libmp3lame', '-q:a', '2',
            str(destination),
        ],
        check=True, capture_output=True,
    )
