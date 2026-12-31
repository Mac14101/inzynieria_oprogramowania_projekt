import os
from pathlib import Path

from dotenv import load_dotenv


ENV_FILE = Path(__file__).resolve().parents[1] / '.env'
load_dotenv(ENV_FILE)


def get_env(name: str, default: str | None = None) -> str | None:
    return os.getenv(name, default)


def get_database_url() -> str:
    database_url = get_env('DATABASE_URL')
    if database_url:
        return database_url
    database_path = ENV_FILE.parent / 'reporters_watch.db'
    return f'sqlite:///{database_path.as_posix()}'


def get_media_upload_dir() -> Path:
    upload_dir = get_env('MEDIA_UPLOAD_DIR')
    if not upload_dir:
        raise RuntimeError('MEDIA_UPLOAD_DIR is not defined')

    directory = Path(upload_dir)
    if not directory.is_absolute():
        directory = ENV_FILE.parent / directory
    directory.mkdir(parents=True, exist_ok=True)
    return directory
