"""Proste API przetwarzania plików wideo i audio."""
from fastapi import FastAPI

from .routers import anonimize

app = FastAPI(title='ReportersWatch - przetwarzanie obrazu i dźwięku')

@app.get('/ping')
def ping():
    return {'ping': 'pong'}

app.include_router(anonimize.router)