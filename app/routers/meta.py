from fastapi import APIRouter

from ..config import get_settings

router = APIRouter(tags=["meta"])


@router.get("/")
def read_root():
    settings = get_settings()
    return {"message": f"halo dari {settings.app_name}"}


@router.get("/ping")
def read_ping():
    return {"ping": "pong"}
