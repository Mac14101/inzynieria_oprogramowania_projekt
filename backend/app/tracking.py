"""Krótkie podtrzymanie masek przez przepływ optyczny między detekcjami."""
import cv2
import numpy as np
from .vision import Box


class MaskTracker:
    def __init__(self, max_missing=3):
        self.previous = None
        self.tracks = []
        self.max_missing = max_missing

    def update(self, frame, detections):
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        carried = []
        if self.previous is not None:
            for box, age in self.tracks:
                if age >= self.max_missing:
                    continue
                mask = np.zeros_like(gray)
                mask[max(0, box.y1):max(0, box.y2), max(0, box.x1):max(0, box.x2)] = 255
                points = cv2.goodFeaturesToTrack(self.previous, maxCorners=40, qualityLevel=0.01, minDistance=3, mask=mask)
                if points is None:
                    continue
                moved, status, _ = cv2.calcOpticalFlowPyrLK(self.previous, gray, points, None)
                if moved is None or status is None:
                    continue
                good = status.ravel() == 1
                if good.sum() < 3:
                    continue
                shift = np.median((moved - points).reshape(-1, 2)[good], axis=0)
                dx, dy = int(round(float(shift[0]))), int(round(float(shift[1])))
                shifted = Box(box.x1 + dx, box.y1 + dy, box.x2 + dx, box.y2 + dy)
                if not any(_overlap(shifted, current) for current in detections):
                    carried.append((shifted, age + 1))
        self.tracks = [(box, 0) for box in detections] + carried
        self.previous = gray
        return [box for box, _ in self.tracks]


def _overlap(a, b):
    intersection = max(0, min(a.x2, b.x2) - max(a.x1, b.x1)) * max(0, min(a.y2, b.y2) - max(a.y1, b.y1))
    smaller = min((a.x2-a.x1)*(a.y2-a.y1), (b.x2-b.x1)*(b.y2-b.y1))
    return smaller > 0 and intersection / smaller > 0.3
