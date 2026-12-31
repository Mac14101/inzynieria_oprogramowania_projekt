from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker
from sqlalchemy.pool import StaticPool

from ..config import get_database_url


DATABASE_URL = get_database_url()

if DATABASE_URL in ('sqlite://', 'sqlite:///:memory:'):
    engine = create_engine(
        DATABASE_URL,
        echo=False,
        future=True,
        connect_args={'check_same_thread': False},
        poolclass=StaticPool,
    )
else:
    engine = create_engine(DATABASE_URL, echo=False, future=True)

session_maker = sessionmaker(
    bind=engine, autoflush=False, autocommit=False, expire_on_commit=False
)


class Base(DeclarativeBase):
    pass


def init_db():
    from . import entities

    Base.metadata.create_all(bind=engine)


def get_db():
    db = session_maker()
    try:
        yield db
    finally:
        db.close()
