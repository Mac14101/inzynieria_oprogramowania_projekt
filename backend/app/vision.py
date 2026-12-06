"""Detekcja i trwałe maskowanie obszarów obrazu."""
from dataclasses import dataclass
import math
import hashlib
import os
from pathlib import Path

import cv2


@dataclass(frozen=True)
class Box:
    x1: int
    y1: int
    x2: int
    y2: int


def expand_box(box, width, height, margin=0.15):
    dx = (box.x2 - box.x1) * margin
    dy = (box.y2 - box.y1) * margin
    return Box(max(0, math.floor(box.x1 - dx)), max(0, math.floor(box.y1 - dy)),
               min(width, math.ceil(box.x2 + dx)), min(height, math.ceil(box.y2 + dy)))


def blur_boxes(frame, boxes, margin=0.15):
    height, width = frame.shape[:2]
    for box in boxes:
        box = expand_box(box, width, height, margin)
        if box.x1 >= box.x2 or box.y1 >= box.y2:
            continue
        region = frame[box.y1:box.y2, box.x1:box.x2]
        region[:] = cv2.resize(cv2.resize(region, (1, 1), interpolation=cv2.INTER_AREA),
                               (box.x2 - box.x1, box.y2 - box.y1), interpolation=cv2.INTER_NEAREST)
    return frame


class YoloDetector:
    PLATE_NAMES = {'license_plate', 'licence_plate', 'license plate', 'licence plate', 'plate'}

    def __init__(self, weights: str, confidence: float = 0.05):
        if not Path(weights).is_file():
            raise ValueError(f'Nie znaleziono pliku wag modelu: {weights}')
        expected = os.environ.get('PLATE_MODEL_SHA256')
        if expected:
            with open(weights, 'rb') as model_file:
                digest = hashlib.file_digest(model_file, 'sha256').hexdigest()
            if digest.lower() != expected.strip().lower():
                raise ValueError('Suma SHA-256 modelu nie zgadza się z PLATE_MODEL_SHA256')
        from ultralytics import YOLO
        self.model = YOLO(weights)
        names = self.model.names
        self.classes = [int(i) for i, name in names.items() if name.lower().strip() in self.PLATE_NAMES]
        if not self.classes:
            raise ValueError(f'Model nie zawiera rozpoznanej klasy tablicy: {names}')
        self.confidence = confidence

    def detect(self, frame):
        results = self.model.predict(frame, conf=self.confidence, classes=self.classes, imgsz=1280, verbose=False)
        return [Box(math.floor(x1), math.floor(y1), math.ceil(x2), math.ceil(y2))
                for result in results for x1, y1, x2, y2 in result.boxes.xyxy.cpu().tolist()]


class FaceDetector:
    def __init__(self):
        self.model = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        if self.model.empty():
            raise RuntimeError('Nie można załadować detektora twarzy')

    def detect(self, frame):
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        return [Box(x, y, x + w, y + h) for x, y, w, h in self.model.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5)]
