import logging
import secrets
from contextlib import asynccontextmanager

from fastapi import FastAPI
from starlette.middleware.sessions import SessionMiddleware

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
    elif not settings.session_secret:
        logger.warning("SHORTENER_SESSION_SECRET kosong - session acak tiap restart (mode development).")
    yield


app = FastAPI(title=settings.app_name, version="0.1.0", lifespan=lifespan)

app.add_middleware(SessionMiddleware, secret_key=settings.session_secret or secrets.token_urlsafe(32))
app.include_router(dashboard.router)
app.include_router(links.router)
app.include_router(meta.router)
app.include_router(redirect.router)
