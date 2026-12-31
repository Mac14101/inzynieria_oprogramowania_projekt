from sqlalchemy import create_engine, inspect, text
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from ..config import get_database_url


DATABASE_URL = get_database_url()

engine = create_engine(DATABASE_URL, echo=False, future=True)

session_maker = sessionmaker(
    bind=engine, autoflush=False, autocommit=False, expire_on_commit=False
)


class Base(DeclarativeBase):
    pass


def init_db():
    from . import entities

    Base.metadata.create_all(bind=engine)

    media_columns = {column['name'] for column in inspect(engine).get_columns('media')}
    metadata_columns = {
        'file_extension': "VARCHAR(32) NOT NULL DEFAULT ''",
        'file_size': 'INTEGER NOT NULL DEFAULT 0',
        'resolution': 'VARCHAR(32)',
        'is_audio': 'BOOLEAN NOT NULL DEFAULT false',
    }
    missing_columns = [
        (name, definition)
        for name, definition in metadata_columns.items()
        if name not in media_columns
    ]
    if missing_columns:
        with engine.begin() as connection:
            for name, definition in missing_columns:
                connection.execute(
                    text(f'ALTER TABLE media ADD COLUMN {name} {definition}')
                )


def get_db():
    db = session_maker()
    try:
        yield db
    finally:
        db.close()
