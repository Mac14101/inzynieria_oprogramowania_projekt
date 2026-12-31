import mimetypes
from datetime import datetime
from pathlib import Path
from typing import BinaryIO
from uuid import UUID, uuid4

import cv2
from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..config import get_media_upload_dir
from ..database import get_db
from ..database.entities import Media, MediaConfiguration, OriginalFile

router = APIRouter(prefix='/api/media', tags=['media'])
MEDIA_UPLOAD_DIR = get_media_upload_dir()
MAX_MEDIA_FILE_SIZE = 1024 * 1024 * 1024
ALLOWED_MEDIA_TYPES = {
    '.mp4': {'video/mp4'},
    '.mov': {'video/quicktime'},
    '.mp3': {'audio/mpeg', 'audio/mp3'},
}
COPY_CHUNK_SIZE = 1024 * 1024


class OriginalFileResponse(BaseModel):
    id: UUID
    media_id: UUID
    path: str

    model_config = {'from_attributes': True}


class ProcessedFileResponse(BaseModel):
    id: UUID
    media_id: UUID
    path: str

    model_config = {'from_attributes': True}


class MediaConfigurationResponse(BaseModel):
    id: UUID
    media_id: UUID
    text: bool
    voice: bool
    face: bool

    model_config = {'from_attributes': True}


class MediaResponse(BaseModel):
    id: UUID
    name: str
    file_extension: str
    file_size: int
    resolution: str | None
    is_audio: bool
    created_at: datetime
    status: str
    original_file: OriginalFileResponse | None
    processed_file: ProcessedFileResponse | None
    media_configuration: MediaConfigurationResponse | None

    model_config = {'from_attributes': True}


def get_media_info(path: Path, content_type: str | None) -> tuple[str, int, str | None, bool]:
    extension = path.suffix.lower()
    mime_type = content_type or mimetypes.guess_type(path.name)[0] or ''
    is_audio = mime_type.lower().startswith('audio/')
    resolution = None

    if not is_audio:
        capture = cv2.VideoCapture(str(path))
        try:
            if capture.isOpened():
                width = int(capture.get(cv2.CAP_PROP_FRAME_WIDTH))
                height = int(capture.get(cv2.CAP_PROP_FRAME_HEIGHT))
                if width > 0 and height > 0:
                    resolution = f'{width}x{height}'
        finally:
            capture.release()

    return extension, path.stat().st_size, resolution, is_audio


def validate_upload(file: UploadFile) -> str:
    filename = file.filename or ''
    extension = Path(filename).suffix.lower()
    if extension not in ALLOWED_MEDIA_TYPES:
        raise HTTPException(
            status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            'Unsupported media type',
        )

    content_type = (file.content_type or '').lower()
    if content_type not in ALLOWED_MEDIA_TYPES[extension]:
        raise HTTPException(
            status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            'File content type does not match its extension',
        )
    return extension


def save_upload(source: BinaryIO, destination: Path) -> int:
    size = 0
    with destination.open('xb') as output:
        while chunk := source.read(COPY_CHUNK_SIZE):
            size += len(chunk)
            if size > MAX_MEDIA_FILE_SIZE:
                raise HTTPException(
                    status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                    'Media file is too large',
                )
            output.write(chunk)
    return size


@router.get('', response_model=list[MediaResponse])
def get_media_list(db: Session = Depends(get_db)):
    return db.scalars(select(Media).order_by(Media.created_at)).all()


@router.get('/{media_id}', response_model=MediaResponse)
def get_media(media_id: UUID, db: Session = Depends(get_db)):
    media = db.get(Media, media_id)
    if media is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Media not found')
    return media


@router.post('', response_model=MediaResponse, status_code=status.HTTP_201_CREATED)
def create_media(
    name: str = Form(..., min_length=1, max_length=255),
    file: UploadFile = File(...),
    text: bool = Form(True),
    voice: bool = Form(True),
    face: bool = Form(True),
    db: Session = Depends(get_db),
):
    name = name.strip()
    if not name:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, 'Name cannot be blank')

    suffix = validate_upload(file)
    upload_dir = MEDIA_UPLOAD_DIR.resolve()
    upload_dir.mkdir(parents=True, exist_ok=True)
    stored_filename = f'{uuid4()}{suffix}'
    stored_path = (upload_dir / stored_filename).resolve()
    if stored_path.parent != upload_dir:
        raise HTTPException(status.HTTP_500_INTERNAL_SERVER_ERROR, 'Invalid upload directory')

    try:
        save_upload(file.file, stored_path)

        file_extension, file_size, resolution, is_audio = get_media_info(
            stored_path,
            file.content_type,
        )
        media = Media(
            name=name,
            file_extension=file_extension,
            file_size=file_size,
            resolution=resolution,
            is_audio=is_audio,
        )
        media.original_file = OriginalFile(path=str(stored_path))
        media.media_configuration = MediaConfiguration(text=text, voice=voice, face=face)
        db.add(media)
        db.commit()
        return media
    except Exception:
        db.rollback()
        stored_path.unlink(missing_ok=True)
        raise
    finally:
        file.file.close()
