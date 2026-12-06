"""Przetwarzanie każdej klatki i zachowanie ścieżki audio przez FFmpeg."""
import json
from fractions import Fraction
import subprocess
import tempfile
from pathlib import Path

import cv2

from .vision import blur_boxes
from .tracking import MaskTracker


def frame_count(path):
    result = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-count_frames',
                             '-show_entries', 'stream=nb_read_frames', '-of', 'json', str(path)],
                            check=True, capture_output=True, text=True)
    streams = json.loads(result.stdout).get('streams', [])
    if len(streams) != 1 or not str(streams[0].get('nb_read_frames', '')).isdigit():
        raise ValueError('Nie można ustalić liczby klatek wideo')
    return int(streams[0]['nb_read_frames'])


def validate_frame_timing(path):
    """Odrzuć materiał o nieregularnych odstępach klatek przed zmianą FPS."""
    result = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0',
        '-show_entries', 'stream=avg_frame_rate:frame=best_effort_timestamp_time',
        '-of', 'json', str(path)], check=True, capture_output=True, text=True)
    info = json.loads(result.stdout)
    try:
        fps = Fraction(info['streams'][0]['avg_frame_rate'])
        timestamps = [float(frame['best_effort_timestamp_time']) for frame in info['frames']]
    except (KeyError, IndexError, ValueError, ZeroDivisionError) as exc:
        raise ValueError('Nie można zweryfikować czasu klatek wideo') from exc
    if fps <= 0 or len(timestamps) < 2:
        raise ValueError('Za mało danych do weryfikacji czasu klatek wideo')
    step = 1 / float(fps)
    # Dopuszczamy błąd kwantyzacji znacznika czasu, lecz nie brakujące klatki.
    tolerance = max(0.002, step * 0.05)
    if any(abs((b - a) - step) > tolerance for a, b in zip(timestamps, timestamps[1:])):
        raise ValueError('Wideo ma nieregularny czas klatek; przekonwertuj je do stałego FPS')
    if abs(timestamps[0]) > tolerance:
        raise ValueError('Wideo ma przesunięty początek; przygotuj plik ze startem od zera')


def process_video(source: Path, destination: Path, detectors):
    validate_frame_timing(source)
    expected_frames = frame_count(source)
    capture = cv2.VideoCapture(str(source))
    if not capture.isOpened():
        raise ValueError('Nie można otworzyć pliku wideo')
    try:
        fps = capture.get(cv2.CAP_PROP_FPS)
        width = int(capture.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(capture.get(cv2.CAP_PROP_FRAME_HEIGHT))
        if fps <= 0 or width <= 0 or height <= 0:
            raise ValueError('Nieprawidłowe parametry wideo')
        with tempfile.TemporaryDirectory() as temp:
            intermediate = Path(temp) / 'video.mp4'
            writer = cv2.VideoWriter(str(intermediate), cv2.VideoWriter_fourcc(*'mp4v'), fps, (width, height))
            if not writer.isOpened():
                raise RuntimeError('Nie można uruchomić kodera wideo')
            frames = 0
            trackers = [MaskTracker() for _ in detectors]
            try:
                while True:
                    ok, frame = capture.read()
                    if not ok:
                        break
                    boxes = []
                    for detector, tracker in zip(detectors, trackers):
                        boxes.extend(tracker.update(frame, detector.detect(frame)))
                    blur_boxes(frame, boxes)
                    writer.write(frame)
                    frames += 1
            finally:
                writer.release()
            if not frames or frames != expected_frames:
                raise ValueError(f'Niekompletne wideo: odczytano {frames} z {expected_frames} klatek')
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(intermediate), '-i', str(source), '-map', '0:v:0', '-map', '1:a?', '-c:v', 'libx264', '-c:a', 'aac', '-movflags', '+faststart', str(destination)], check=True, capture_output=True)
            if frame_count(destination) != frames:
                destination.unlink(missing_ok=True)
                raise ValueError('Niekompletny plik wynikowy')
    finally:
        capture.release()
