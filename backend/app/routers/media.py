import shutil
from datetime import datetime
from pathlib import Path
from uuid import UUID, uuid4

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..config import get_media_upload_dir
from ..database import get_db
from ..database.entities import Media, MediaConfiguration, OriginalFile

router = APIRouter(prefix='/api/media', tags=['media'])
MEDIA_UPLOAD_DIR = get_media_upload_dir()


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
    created_at: datetime
    status: str
    original_file: OriginalFileResponse | None
    processed_file: ProcessedFileResponse | None
    media_configuration: MediaConfigurationResponse | None

    model_config = {'from_attributes': True}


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
    name: str = Form(...),
    file: UploadFile = File(...),
    text: bool = Form(True),
    voice: bool = Form(True),
    face: bool = Form(True),
    db: Session = Depends(get_db),
):
    suffix = Path(file.filename or '').suffix
    stored_filename = f'{uuid4()}{suffix}'
    stored_path = MEDIA_UPLOAD_DIR / stored_filename

    try:
        with stored_path.open('wb') as destination:
            shutil.copyfileobj(file.file, destination)

        media = Media(name=name)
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
