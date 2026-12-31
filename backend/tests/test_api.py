import os
import unittest
from pathlib import Path
from unittest.mock import patch
from fastapi.testclient import TestClient
from backend.app.main import app


class ApiTest(unittest.TestCase):
    def test_upload_and_receive_video_plates_only(self):
        def process(source, destination, detectors, blur_voice=False):
            self.assertEqual(source.read_bytes(), b'video')
            self.assertEqual(len(detectors), 1)
            Path(destination).write_bytes(b'result')

        with (
            patch.dict(os.environ, {'PLATE_MODEL_PATH': 'plate_model.pt'}),
            patch('backend.app.routers.anonimize.PlateDetector') as plate_detector,
            patch('backend.app.routers.anonimize.process_video', side_effect=process),
        ):
            response = TestClient(app).post(
                '/api/video/blur',
                files={'file': ('test.mp4', b'video', 'video/mp4')},
                data={'blur_plates': 'true', 'blur_faces': 'false'},
            )
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.content, b'result')
            plate_detector.assert_called_once_with('plate_model.pt')

    def test_upload_with_faces_and_plates(self):
        def process(source, destination, detectors, blur_voice=False):
            self.assertEqual(len(detectors), 2)
            Path(destination).write_bytes(b'result_both')

        with (
            patch.dict(os.environ, {'PLATE_MODEL_PATH': 'plate.pt', 'FACE_MODEL_PATH': 'face.pt'}),
            patch('backend.app.routers.anonimize.PlateDetector') as plate_detector,
            patch('backend.app.routers.anonimize.FaceDetector') as face_detector,
            patch('backend.app.routers.anonimize.process_video', side_effect=process),
        ):
            response = TestClient(app).post(
                '/api/video/blur',
                files={'file': ('test.mp4', b'video', 'video/mp4')},
                data={'blur_plates': 'true', 'blur_faces': 'true'},
            )
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.content, b'result_both')
            plate_detector.assert_called_once_with('plate.pt')
            face_detector.assert_called_once_with('face.pt')

    def test_rejects_when_no_masking_selected(self):
        response = TestClient(app).post(
            '/api/video/blur',
            files={'file': ('test.mp4', b'video', 'video/mp4')},
            data={'blur_plates': 'false', 'blur_faces': 'false'},
        )
        self.assertEqual(response.status_code, 400)

    def test_rejects_wrong_extension(self):
        response = TestClient(app).post(
            '/api/video/blur',
            files={'file': ('x.txt', b'video', 'text/plain')},
        )
        self.assertEqual(response.status_code, 400)

    def test_ping(self):
        response = TestClient(app).get('/ping')

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {'ping': 'pong'})


if __name__ == '__main__':
    unittest.main()
