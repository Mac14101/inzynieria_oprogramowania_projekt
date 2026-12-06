import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import numpy as np
from backend.app.evaluate_agh import evaluate
from backend.app.vision import Box


class Capture:
    def __init__(self, _): self.index = 0
    def isOpened(self): return True
    def read(self):
        self.index += 1
        return (True, np.zeros((40, 40, 3), dtype=np.uint8)) if self.index <= 2 else (False, None)
    def release(self): pass


class Detector:
    def __init__(self): self.i = 0
    def detect(self, _):
        self.i += 1
        return [Box(5, 5, 21, 21)] if self.i == 1 else []


class AghEvaluationTest(unittest.TestCase):
    @patch('backend.app.evaluate_agh.cv2.VideoCapture', Capture)
    def test_covered_and_missed_frames(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'annotations.txt'
            path.write_text('1.jpg 6 6 19 6 19 19 6 19\n2.jpg 6 6 19 6 19 19 6 19\n')
            report = evaluate(Path('video.avi'), path, Detector())
            self.assertEqual((report['frames'], report['covered_frames'], report['uncovered_frames']), (2, 1, 1))
            self.assertEqual(report['misses'][0]['frame'], 2)
