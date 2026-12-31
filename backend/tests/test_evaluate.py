import tempfile
import unittest
from pathlib import Path
import cv2
import numpy as np
from backend.app.evaluate import evaluate
from backend.app.vision import Box, expand_box


class Detector:
    def detect(self, frame):
        return [Box(10, 10, 30, 20)]


class EvaluationTests(unittest.TestCase):
    def test_coverage_and_missing_plate(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'images').mkdir()
            (root / 'labels').mkdir()
            cv2.imwrite(str(root / 'images/a.png'), np.zeros((100, 100, 3), dtype=np.uint8))
            (root / 'labels/a.txt').write_text('0 0.2 0.15 0.2 0.1\n0 0.7 0.7 0.1 0.1\n')
            result = evaluate(root / 'images', root / 'labels', Detector())
            self.assertEqual((result['plates'], result['covered'], result['uncovered']), (2, 1, 1))
            self.assertEqual(result['plate_recall'], 0.5)

    def test_margin_clips_to_frame(self):
        self.assertEqual(expand_box(Box(0, 0, 10, 10), 10, 10), Box(0, 0, 10, 10))


if __name__ == '__main__':
    unittest.main()
