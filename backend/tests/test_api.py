import os
import unittest
from pathlib import Path
from unittest.mock import patch
from fastapi.testclient import TestClient
from backend.app.main import app


class ApiTest(unittest.TestCase):
    def test_upload_and_receive_video(self):
        def process(source, destination, detectors):
            self.assertEqual(source.read_bytes(), b'video')
            Path(destination).write_bytes(b'result')
        with patch.dict(os.environ, {'PLATE_MODEL_PATH': 'model.pt'}), patch('backend.app.main.YoloDetector') as detector, patch('backend.app.main.process_video', side_effect=process):
            response = TestClient(app).post('/api/video/blur', files={'file': ('test.mp4', b'video', 'video/mp4')}, data={'blur_faces': 'false'})
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.content, b'result')
            detector.assert_called_once_with('model.pt')

    def test_rejects_wrong_extension(self):
        response = TestClient(app).post('/api/video/blur', files={'file': ('x.txt', b'video', 'text/plain')})
        self.assertEqual(response.status_code, 400)
