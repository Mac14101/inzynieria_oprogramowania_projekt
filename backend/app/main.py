"""Proste API przetwarzania plików wideo i audio."""
import os
import shutil
import tempfile
from pathlib import Path

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse
from starlette.background import BackgroundTask

from .audio import anonymize_audio_file
from .speech_redaction import detect_sensitive_intervals, redaction_filter
from .video import process_video
from .vision import FaceDetector, PlateDetector

app = FastAPI(title='ReportersWatch - przetwarzanie obrazu i dźwięku')


@app.post('/api/video/blur')
def blur_video(
    file: UploadFile = File(...),
    blur_plates: bool = Form(True),
    blur_faces: bool = Form(False),
    blur_voice: bool = Form(False),
    redact_speech: bool = Form(False),
):
    suffix = Path(file.filename or '').suffix.lower()
    if suffix not in {'.mp4', '.mov', '.mp3'}:
        raise HTTPException(400, 'Obsługiwane są pliki MP4, MOV oraz MP3')

    if suffix == '.mp3':
        if not blur_voice:
            raise HTTPException(400, 'Dla plików MP3 zaznacz opcję pseudonimizacji głosu (blur_voice)')
        directory = Path(tempfile.mkdtemp(prefix='reporterswatch-'))
        try:
            source, destination = directory / 'input.mp3', directory / 'output.mp3'
            with source.open('wb') as output:
                shutil.copyfileobj(file.file, output)
            redaction = redaction_filter(detect_sensitive_intervals(source)) if redact_speech else ''
            anonymize_audio_file(source, destination, redaction=redaction)
            source.unlink()
            return FileResponse(
                destination,
                media_type='audio/mpeg',
                filename='pseudonimizowane.mp3',
                background=BackgroundTask(shutil.rmtree, directory, ignore_errors=True),
            )
        except RuntimeError as exc:
            shutil.rmtree(directory, ignore_errors=True)
            raise HTTPException(503, str(exc)) from exc
        except ValueError as exc:
            shutil.rmtree(directory, ignore_errors=True)
            raise HTTPException(400, str(exc)) from exc
        except Exception:
            shutil.rmtree(directory, ignore_errors=True)
            raise
        finally:
            file.file.close()

    if not blur_plates and not blur_faces and not blur_voice and not redact_speech:
        raise HTTPException(400, 'Wybierz co najmniej jeden element do pseudonimizacji (tablice, twarze lub głos)')

    detectors = []
    try:
        if blur_plates:
            plate_weights = os.environ.get('PLATE_MODEL_PATH')
            if not plate_weights:
                raise HTTPException(503, 'Ustaw PLATE_MODEL_PATH na plik wag detektora tablic')
            detectors.append(PlateDetector(plate_weights))

        if blur_faces:
            face_weights = os.environ.get('FACE_MODEL_PATH')
            if not face_weights:
                raise HTTPException(503, 'Ustaw FACE_MODEL_PATH na plik wag detektora twarzy')
            detectors.append(FaceDetector(face_weights))
    except ValueError as exc:
        raise HTTPException(503, f'Błąd konfiguracji modelu detekcji: {exc}') from exc

    directory = Path(tempfile.mkdtemp(prefix='reporterswatch-'))
    try:
        source, destination = directory / ('input' + suffix), directory / 'output.mp4'
        with source.open('wb') as output:
            shutil.copyfileobj(file.file, output)
        if redact_speech:
            raise ValueError('Maskowanie wypowiadanych danych jest na razie dostępne tylko dla MP3')
        process_video(source, destination, detectors, blur_voice=blur_voice)
        source.unlink()
        return FileResponse(
            destination,
            media_type='video/mp4',
            filename='pseudonimizowane.mp4',
            background=BackgroundTask(shutil.rmtree, directory, ignore_errors=True),
        )
    except RuntimeError as exc:
        shutil.rmtree(directory, ignore_errors=True)
        raise HTTPException(503, str(exc)) from exc
    except ValueError as exc:
        shutil.rmtree(directory, ignore_errors=True)
        raise HTTPException(400, str(exc)) from exc
    except Exception:
        shutil.rmtree(directory, ignore_errors=True)
        raise
    finally:
        file.file.close()
