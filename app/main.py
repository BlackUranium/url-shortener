import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI

from .config import get_settings
from .database import Base, engine
from .routers import dashboard, links, meta, redirect

logger = logging.getLogger(__name__)
settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    if not settings.api_key:
        logger.warning("SHORTENER_API_KEY kosong - endpoint tulis terbuka(mode development).")
    yield


app = FastAPI(title=settings.app_name, version="0.1.0", lifespan=lifespan)

app.include_router(dashboard.router)
app.include_router(links.router)
app.include_router(meta.router)
app.include_router(redirect.router)
