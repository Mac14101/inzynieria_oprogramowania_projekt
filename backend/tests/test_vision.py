import unittest
import numpy as np

from backend.app.vision import Box, blur_boxes


class BlurTests(unittest.TestCase):
    def test_blurs_only_clipped_detection(self):
        frame = np.arange(6 * 6 * 3, dtype=np.uint8).reshape((6, 6, 3))
        original = frame.copy()
        blur_boxes(frame, [Box(-2, 1, 3, 5), Box(5, 5, 4, 4)], margin=0)
        self.assertTrue(np.all(frame[1:5, :3] == frame[1, 0]))
        np.testing.assert_array_equal(frame[:, 3:], original[:, 3:])
        np.testing.assert_array_equal(frame[0], original[0])


if __name__ == '__main__':
    unittest.main()
