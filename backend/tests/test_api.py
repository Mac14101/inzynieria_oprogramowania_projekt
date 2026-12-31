import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from backend.app.database import Base
from backend.app.main import app
from backend.app.routers.media import get_db


class ApiTest(unittest.TestCase):
    def test_media_read_endpoints_return_file_info(self):
        engine = create_engine(
            'sqlite:///:memory:',
            connect_args={'check_same_thread': False},
            poolclass=StaticPool,
        )
        Base.metadata.create_all(engine)
        testing_session = sessionmaker(bind=engine, expire_on_commit=False)

        def override_get_db():
            db = testing_session()
            try:
                yield db
            finally:
                db.close()

        app.dependency_overrides[get_db] = override_get_db
        try:
            with tempfile.TemporaryDirectory() as upload_directory:
                capture = MagicMock()
                capture.isOpened.return_value = True
                capture.get.side_effect = [1920, 1080]
                with (
                    patch('backend.app.main.init_db'),
                    patch(
                        'backend.app.routers.media.MEDIA_UPLOAD_DIR',
                        Path(upload_directory),
                    ),
                    patch(
                        'backend.app.routers.media.cv2.VideoCapture',
                        return_value=capture,
                    ),
                ):
                    with TestClient(app) as client:
                        response = client.post(
                            '/api/media',
                            data={'name': 'Test media'},
                            files={
                                'file': ('test.mp4', b'video', 'video/mp4'),
                            },
                        )
                        self.assertEqual(response.status_code, 201)
                        media = response.json()
                        self.assertEqual(media['file_extension'], '.mp4')
                        self.assertEqual(media['file_size'], 5)
                        self.assertEqual(media['resolution'], '1920x1080')
                        self.assertFalse(media['is_audio'])
                        stored_file = Path(media['original_file']['path'])
                        self.assertTrue(stored_file.is_file())
                        self.assertEqual(stored_file.parent, Path(upload_directory).resolve())

                        detail = client.get(f"/api/media/{media['id']}").json()
                        listing = client.get('/api/media').json()
                        self.assertEqual(detail['resolution'], '1920x1080')
                        self.assertEqual(listing[0]['file_size'], 5)

                        audio_response = client.post(
                            '/api/media',
                            data={'name': 'Test audio'},
                            files={
                                'file': ('test.mp3', b'audio', 'audio/mpeg'),
                            },
                        )
                        self.assertEqual(audio_response.status_code, 201)
                        self.assertEqual(
                            audio_response.json()['file_extension'],
                            '.mp3',
                        )
                        self.assertTrue(audio_response.json()['is_audio'])
                        self.assertIsNone(audio_response.json()['resolution'])

                        rejected = client.post(
                            '/api/media',
                            data={'name': 'Rejected file'},
                            files={
                                'file': ('test.txt', b'not media', 'text/plain'),
                            },
                        )
                        self.assertEqual(rejected.status_code, 415)

                        unsupported_format = client.post(
                            '/api/media',
                            data={'name': 'Unsupported format'},
                            files={
                                'file': ('test.wav', b'audio', 'audio/wav'),
                            },
                        )
                        self.assertEqual(unsupported_format.status_code, 415)
        finally:
            app.dependency_overrides.clear()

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
