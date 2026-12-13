"""Przetwarzanie każdej klatki z buforem wstecznym i opcjonalną pseudonimizacją audio przez FFmpeg."""
from collections import deque
from fractions import Fraction
import json
import subprocess
import tempfile
from pathlib import Path

import cv2
import numpy as np

from .audio import _build_voice_filter, has_audio_stream
from .tracking import MaskTracker, _overlap
from .vision import Box, blur_boxes


def frame_count(path):
    result = subprocess.run(
        ['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-count_frames',
         '-show_entries', 'stream=nb_read_frames', '-of', 'json', str(path)],
        check=True, capture_output=True, text=True,
    )
    streams = json.loads(result.stdout).get('streams', [])
    if len(streams) != 1 or not str(streams[0].get('nb_read_frames', '')).isdigit():
        raise ValueError('Nie można ustalić liczby klatek wideo')
    return int(streams[0]['nb_read_frames'])


def validate_frame_timing(path):
    result = subprocess.run(
        ['ffprobe', '-v', 'error', '-select_streams', 'v:0',
         '-show_entries', 'stream=avg_frame_rate:frame=best_effort_timestamp_time',
         '-of', 'json', str(path)],
        check=True, capture_output=True, text=True,
    )
    info = json.loads(result.stdout)
    try:
        fps = Fraction(info['streams'][0]['avg_frame_rate'])
        timestamps = [float(frame['best_effort_timestamp_time']) for frame in info['frames']]
    except (KeyError, IndexError, ValueError, ZeroDivisionError) as exc:
        raise ValueError('Nie można zweryfikować czasu klatek wideo') from exc
    if fps <= 0 or len(timestamps) < 2:
        raise ValueError('Za mało danych do weryfikacji czasu klatek wideo')
    step = 1 / float(fps)
    tolerance = max(0.002, step * 0.05)
    if any(abs((b - a) - step) > tolerance for a, b in zip(timestamps, timestamps[1:])):
        raise ValueError('Wideo ma nieregularny czas klatek; przekonwertuj je do stałego FPS')
    if abs(timestamps[0]) > tolerance:
        raise ValueError('Wideo ma przesunięty początek; przygotuj plik ze startem od zera')


def _shift_box_backward(prev_gray, curr_gray, box: Box) -> Box:
    h, w = prev_gray.shape[:2]
    margin_x = max(8, int((box.x2 - box.x1) * 0.4))
    margin_y = max(6, int((box.y2 - box.y1) * 0.5))
    x1 = max(0, box.x1 - margin_x)
    y1 = max(0, box.y1 - margin_y)
    x2 = min(w, box.x2 + margin_x)
    y2 = min(h, box.y2 + margin_y)

    dx, dy = 0, 0
    if x2 - x1 >= 6 and y2 - y1 >= 6:
        mask = np.zeros_like(curr_gray)
        mask[y1:y2, x1:x2] = 255
        points = cv2.goodFeaturesToTrack(curr_gray, maxCorners=40, qualityLevel=0.01, minDistance=2, mask=mask)
        if points is not None:
            moved, status, _ = cv2.calcOpticalFlowPyrLK(curr_gray, prev_gray, points, None)
            if moved is not None and status is not None:
                good = status.ravel() == 1
                if good.sum() >= 3:
                    shift = np.median((moved - points).reshape(-1, 2)[good], axis=0)
                    dx, dy = int(round(float(shift[0]))), int(round(float(shift[1])))

    pad = 1
    return Box(
        max(0, box.x1 + dx - pad),
        max(0, box.y1 + dy - pad),
        min(w, box.x2 + dx + pad),
        min(h, box.y2 + dy + pad),
    )


def _propagate_backward(buffer: deque):
    if len(buffer) < 2:
        return
    for idx in range(len(buffer) - 1, 0, -1):
        curr_frame, curr_gray, curr_boxes = buffer[idx]
        prev_frame, prev_gray, prev_boxes = buffer[idx - 1]
        for box in curr_boxes:
            if not any(_overlap(box, p_box) > 0.2 for p_box in prev_boxes):
                back_box = _shift_box_backward(prev_gray, curr_gray, box)
                if back_box.x1 < back_box.x2 and back_box.y1 < back_box.y2:
                    prev_boxes.append(back_box)


def process_video(
    source: Path,
    destination: Path,
    detectors,
    lookahead_frames: int = 8,
    blur_voice: bool = False,
    redaction: str = '',
):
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

        if expected_frames / fps > 1800:
            raise ValueError('Maksymalna długość nagrania wynosi 30 minut')

        with tempfile.TemporaryDirectory() as temp:
            intermediate = Path(temp) / 'video.mp4'
            writer = cv2.VideoWriter(str(intermediate), cv2.VideoWriter_fourcc(*'mp4v'), fps, (width, height))
            if not writer.isOpened():
                raise RuntimeError('Nie można uruchomić kodera wideo')
            frames = 0
            trackers = [MaskTracker() for _ in detectors]
            buffer: deque[tuple[np.ndarray, np.ndarray, list[Box]]] = deque()

            try:
                while True:
                    ok, frame = capture.read()
                    if not ok:
                        break
                    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                    boxes: list[Box] = []
                    for detector, tracker in zip(detectors, trackers):
                        boxes.extend(tracker.update(frame, detector.detect(frame)))

                    buffer.append((frame, gray, boxes))
                    _propagate_backward(buffer)

                    if len(buffer) > lookahead_frames:
                        out_frame, _, out_boxes = buffer.popleft()
                        blur_boxes(out_frame, out_boxes)
                        writer.write(out_frame)
                        frames += 1

                while buffer:
                    out_frame, _, out_boxes = buffer.popleft()
                    blur_boxes(out_frame, out_boxes)
                    writer.write(out_frame)
                    frames += 1
            finally:
                writer.release()

            if not frames or frames != expected_frames:
                raise ValueError(f'Niekompletne wideo: odczytano {frames} z {expected_frames} klatek')

            ffmpeg_cmd = [
                'ffmpeg', '-v', 'error', '-y',
                '-i', str(intermediate),
                '-i', str(source),
                '-map', '0:v:0',
                '-map', '1:a?',
                '-c:v', 'libx264',
                '-preset', 'veryfast',
            ]
            if (blur_voice or redaction) and has_audio_stream(source):
                filters = [redaction, _build_voice_filter() if blur_voice else '']
                ffmpeg_cmd.extend(['-af', ','.join(filter(None, filters))])
            ffmpeg_cmd.extend(['-c:a', 'aac', '-movflags', '+faststart', str(destination)])

            subprocess.run(ffmpeg_cmd, check=True, capture_output=True)
            if frame_count(destination) != frames:
                destination.unlink(missing_ok=True)
                raise ValueError('Niekompletny plik wynikowy')
    finally:
        capture.release()
