"""Proste API przetwarzania plików wideo."""
import os
import shutil
import tempfile
from pathlib import Path

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse
from starlette.background import BackgroundTask

from .video import process_video
from .vision import FaceDetector, YoloDetector

app = FastAPI(title='ReportersWatch - przetwarzanie obrazu')


@app.post('/api/video/blur')
def blur_video(file: UploadFile = File(...), blur_faces: bool = Form(False)):
    suffix = Path(file.filename or '').suffix.lower()
    if suffix not in {'.mp4', '.mov'}:
        raise HTTPException(400, 'Obsługiwane są pliki MP4 i MOV')
    weights = os.environ.get('PLATE_MODEL_PATH')
    if not weights:
        raise HTTPException(503, 'Ustaw PLATE_MODEL_PATH na plik wag detektora tablic')
    directory = Path(tempfile.mkdtemp(prefix='reporterswatch-'))
    try:
        source, destination = directory / ('input' + suffix), directory / 'output.mp4'
        with source.open('wb') as output:
            shutil.copyfileobj(file.file, output)
        detectors = [YoloDetector(weights)]
        if blur_faces:
            detectors.append(FaceDetector())
        process_video(source, destination, detectors)
        source.unlink()
        return FileResponse(destination, media_type='video/mp4', filename='pseudonimizowane.mp4', background=BackgroundTask(shutil.rmtree, directory, ignore_errors=True))
    except ValueError as exc:
        shutil.rmtree(directory, ignore_errors=True)
        raise HTTPException(400, str(exc)) from exc
    except Exception:
        shutil.rmtree(directory, ignore_errors=True)
        raise
    finally:
        file.file.close()
