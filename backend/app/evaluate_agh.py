"""Ocena masek względem wielokątów AGH w kolejnych klatkach nagrania."""
import argparse
import json
from pathlib import Path

import cv2
import numpy as np

from .tracking import MaskTracker
from .vision import YoloDetector, expand_box


def evaluate(video, annotations, detector, threshold=0.99):
    rows = {}
    for line in annotations.read_text().splitlines():
        parts = line.replace(',', ' ').split()
        if len(parts) != 9:
            raise ValueError(f'Niepoprawny wiersz: {line}')
        number = int(Path(parts[0]).stem)
        if number in rows:
            raise ValueError(f'Powtórzona klatka: {number}')
        rows[number] = np.array([int(v) for v in parts[1:]], dtype=np.int32).reshape(4, 2)
    cap = cv2.VideoCapture(str(video))
    if not cap.isOpened():
        raise ValueError('Nie można otworzyć nagrania')
    tracker = MaskTracker()
    count = visible = covered = occluded = 0
    misses = []
    try:
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            count += 1
            if count not in rows:
                raise ValueError(f'Brak adnotacji klatki {count}')
            h, w = frame.shape[:2]
            detected = detector.detect(frame)
            boxes = tracker.update(frame, detected)
            polygon = rows[count]
            if not polygon.any():
                occluded += 1
                continue
            truth = np.zeros((h, w), dtype=np.uint8)
            cv2.fillPoly(truth, [polygon], 1)
            mask = np.zeros((h, w), dtype=np.uint8)
            for box in boxes:
                box = expand_box(box, w, h)
                if box.x1 < box.x2 and box.y1 < box.y2:
                    mask[box.y1:box.y2, box.x1:box.x2] = 1
            pixels = int(truth.sum())
            if not pixels:
                raise ValueError(f'Pusta adnotacja, klatka {count}')
            coverage = float((truth & mask).sum() / pixels)
            visible += 1
            if coverage >= threshold:
                covered += 1
            else:
                misses.append({'frame': count, 'coverage': round(coverage, 5), 'detections': len(detected)})
    finally:
        cap.release()
    if count != len(rows) or set(rows) != set(range(1, count + 1)):
        raise ValueError(f'Niezgodna liczba klatek i adnotacji: {count} / {len(rows)}')
    if not visible:
        raise ValueError('Brak widocznych tablic')
    return {'video': video.name, 'frames': count, 'visible_frames': visible,
            'fully_occluded_frames': occluded, 'coverage_threshold': threshold,
            'covered_frames': covered, 'uncovered_frames': len(misses),
            'frame_recall': covered / visible, 'misses': misses}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--video', type=Path, required=True)
    parser.add_argument('--annotations', type=Path, required=True)
    parser.add_argument('--weights', required=True)
    parser.add_argument('--coverage', type=float, default=0.99)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    if not 0 < args.coverage <= 1:
        parser.error('Próg pokrycia musi być większy od 0 i nie większy od 1')
    report = evaluate(args.video, args.annotations, YoloDetector(args.weights), args.coverage)
    args.output.write_text(json.dumps(report, indent=2, ensure_ascii=False) + '\n')
    print(json.dumps({key: value for key, value in report.items() if key != 'misses'}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
