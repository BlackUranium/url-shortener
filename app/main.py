from contextlib import asynccontextmanager

from fastapi import FastAPI

from . import models  # noqa: F401
from .config import get_settings
from .database import Base, engine
from .routers import meta

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(title=settings.app_name, version="0.1.0", lifespan=lifespan)
app.include_router(meta.router)
