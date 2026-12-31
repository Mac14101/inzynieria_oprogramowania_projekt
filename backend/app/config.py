import os
from pathlib import Path

from dotenv import load_dotenv


ENV_FILE = Path(__file__).resolve().parents[1] / '.env'
load_dotenv(ENV_FILE)


def get_env(name: str, default: str | None = None) -> str | None:
    return os.getenv(name, default)


def get_database_url() -> str:
    database_url = get_env('DATABASE_URL')
    return database_url or 'sqlite:///:memory:'
