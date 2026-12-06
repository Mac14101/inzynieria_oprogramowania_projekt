"""Ciągłe śledzenie i podtrzymanie masek między detekcjami (zgodne z NF-05)."""
from dataclasses import dataclass
import cv2
import numpy as np
from .vision import Box


@dataclass
class _Track:
    box: Box
    age: int = 0
    vx: float = 0.0
    vy: float = 0.0


class MaskTracker:
    def __init__(self, max_missing: int = 6):
        self.previous = None
        self.tracks: list[_Track] = []
        self.max_missing = max_missing

    def update(self, frame, detections: list[Box]) -> list[Box]:
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        h, w = gray.shape[:2]

        updated_tracks: list[_Track] = []
        for det in detections:
            best_prev = self._match_previous(det)
            if best_prev is not None:
                prev_cx = (best_prev.box.x1 + best_prev.box.x2) / 2.0
                prev_cy = (best_prev.box.y1 + best_prev.box.y2) / 2.0
                cur_cx = (det.x1 + det.x2) / 2.0
                cur_cy = (det.y1 + det.y2) / 2.0
                vx = 0.7 * (cur_cx - prev_cx) + 0.3 * best_prev.vx
                vy = 0.7 * (cur_cy - prev_cy) + 0.3 * best_prev.vy
                updated_tracks.append(_Track(box=det, age=0, vx=vx, vy=vy))
            else:
                updated_tracks.append(_Track(box=det, age=0, vx=0.0, vy=0.0))

        if self.previous is not None:
            for track in self.tracks:
                if track.age >= self.max_missing:
                    continue

                dx, dy = self._estimate_shift(gray, track, w, h)
                pad = 1
                shifted = Box(
                    max(0, track.box.x1 + dx - pad),
                    max(0, track.box.y1 + dy - pad),
                    min(w, track.box.x2 + dx + pad),
                    min(h, track.box.y2 + dy + pad),
                )
                if shifted.x1 >= shifted.x2 or shifted.y1 >= shifted.y2:
                    continue

                if not any(_overlap(shifted, current) for current in detections):
                    updated_tracks.append(
                        _Track(
                            box=shifted,
                            age=track.age + 1,
                            vx=float(dx),
                            vy=float(dy),
                        )
                    )

        self.tracks = updated_tracks
        self.previous = gray
        return [track.box for track in self.tracks]

    def _match_previous(self, det: Box) -> _Track | None:
        best_track = None
        best_score = 0.2
        for track in self.tracks:
            score = _overlap(det, track.box)
            if score > best_score:
                best_score = score
                best_track = track
        return best_track

    def _estimate_shift(self, gray, track: _Track, width: int, height: int) -> tuple[int, int]:
        margin_x = max(8, int((track.box.x2 - track.box.x1) * 0.4))
        margin_y = max(6, int((track.box.y2 - track.box.y1) * 0.5))
        x1 = max(0, track.box.x1 - margin_x)
        y1 = max(0, track.box.y1 - margin_y)
        x2 = min(width, track.box.x2 + margin_x)
        y2 = min(height, track.box.y2 + margin_y)

        if x2 - x1 >= 6 and y2 - y1 >= 6:
            mask = np.zeros_like(gray)
            mask[y1:y2, x1:x2] = 255
            points = cv2.goodFeaturesToTrack(
                self.previous, maxCorners=40, qualityLevel=0.01, minDistance=2, mask=mask
            )
            if points is not None:
                moved, status, _ = cv2.calcOpticalFlowPyrLK(self.previous, gray, points, None)
                if moved is not None and status is not None:
                    good = status.ravel() == 1
                    if good.sum() >= 3:
                        shift = np.median((moved - points).reshape(-1, 2)[good], axis=0)
                        return int(round(float(shift[0]))), int(round(float(shift[1])))

        return int(round(track.vx)), int(round(track.vy))


def _overlap(a: Box, b: Box) -> float:
    intersection = max(0, min(a.x2, b.x2) - max(a.x1, b.x1)) * max(0, min(a.y2, b.y2) - max(a.y1, b.y1))
    smaller = min((a.x2 - a.x1) * (a.y2 - a.y1), (b.x2 - b.x1) * (b.y2 - b.y1))
    return (intersection / smaller) if smaller > 0 else 0.0