"""Proste API przetwarzania plików wideo i audio."""
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI

from .database import DATABASE_URL, init_db
from .routers import anonimize, media


logger = logging.getLogger(__name__)
logging.basicConfig(
    level=logging.INFO,
    format='%(levelname)s:     %(message)s',
)


@asynccontextmanager
async def lifespan(_: FastAPI):
    logger.info('Initializing database: %s', DATABASE_URL)
    init_db()
    logger.info('Database structure created')
    yield


app = FastAPI(
    title='ReportersWatch - przetwarzanie obrazu i dźwięku',
    lifespan=lifespan,
)

@app.get('/ping')
def ping():
    return {'ping': 'pong'}

app.include_router(anonimize.router)
app.include_router(media.router)