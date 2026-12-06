"""Ocena pokrycia anotacji YOLO maskami detektora na zbiorze obrazów."""
import argparse
import json
from pathlib import Path

import cv2
import numpy as np
from .vision import Box, YoloDetector, expand_box


def evaluate(images, labels, detector, threshold=0.99):
    total = covered = false_negatives = image_count = 0
    details = []
    for image_path in sorted(p for p in images.iterdir() if p.suffix.lower() in {'.jpg', '.jpeg', '.png'}):
        label_path = labels / (image_path.stem + '.txt')
        if not label_path.is_file():
            raise ValueError(f'Brak pliku anotacji: {label_path}')
        frame = cv2.imread(str(image_path))
        if frame is None:
            raise ValueError(f'Nie można odczytać obrazu: {image_path}')
        h, w = frame.shape[:2]
        mask = np.zeros((h, w), dtype=np.uint8)
        for box in detector.detect(frame):
            box = expand_box(box, w, h)
            mask[box.y1:box.y2, box.x1:box.x2] = 1
        image_count += 1
        for line in label_path.read_text().splitlines():
            fields = line.split()
            if len(fields) != 5 or fields[0] != '0':
                raise ValueError(f'Nieprawidłowa anotacja (oczekiwana klasa 0): {label_path}')
            cx, cy, bw, bh = map(float, fields[1:])
            if not (0 <= cx <= 1 and 0 <= cy <= 1 and 0 < bw <= 1 and 0 < bh <= 1 and cx-bw/2 >= 0 and cy-bh/2 >= 0 and cx+bw/2 <= 1 and cy+bh/2 <= 1):
                raise ValueError(f'Współrzędne poza obrazem: {label_path}')
            import math
            box = Box(max(0, math.floor((cx-bw/2)*w)), max(0, math.floor((cy-bh/2)*h)), min(w, math.ceil((cx+bw/2)*w)), min(h, math.ceil((cy+bh/2)*h)))
            area = mask[box.y1:box.y2, box.x1:box.x2]
            coverage = float(area.mean()) if area.size else 0.0
            total += 1
            if coverage >= threshold:
                covered += 1
            else:
                false_negatives += 1
                details.append({'image': image_path.name, 'coverage': round(coverage, 4)})
    if not image_count or not total:
        raise ValueError('Zbiór musi zawierać obrazy i co najmniej jedną anotację tablicy')
    return {'images': image_count, 'plates': total, 'covered': covered, 'uncovered': false_negatives,
            'coverage_threshold': threshold, 'plate_recall': covered / total, 'misses': details}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--images', type=Path, required=True)
    parser.add_argument('--labels', type=Path, required=True)
    parser.add_argument('--weights', required=True)
    parser.add_argument('--confidence', type=float, default=0.05)
    parser.add_argument('--coverage', type=float, default=0.99)
    args = parser.parse_args()
    if not 0 < args.coverage <= 1 or not 0 <= args.confidence <= 1:
        parser.error('Nieprawidłowy próg')
    print(json.dumps(evaluate(args.images, args.labels, YoloDetector(args.weights, args.confidence), args.coverage), ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
