from fastapi import FastAPI

from .config import get_settings
from .routers import meta

settings = get_settings()

app = FastAPI(title=settings.app_name, version="0.1.0")
app.include_router(meta.router)


@app.get("/")
def read_root():
    return {"message": "Halo, ini URL shortener pertamaku"}


@app.get("/ping")
def read_ping():
    return {"ping": "pong"}
