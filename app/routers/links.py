from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from ..database import get_db
from ..schemas import LinkCreate, LinkRead
from ..services import (
    LinkNotFound,
    SlugAlreadyExists,
    create_link,
    get_link,
)

router = APIRouter(prefix="/api/links", tags=["links"])

DbSessionDep = Annotated[Session, Depends(get_db)]


@router.post("", response_model=LinkRead, status_code=status.HTTP_201_CREATED)
def create(payload: LinkCreate, db: DbSessionDep) -> LinkRead:
    try:
        link = create_link(db, target_url=str(payload.url), slug=payload.slug)
    except SlugAlreadyExists:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Slug sudah ada.",
        ) from None
    return LinkRead.from_link(link)


@router.get("/{slug}", response_model=LinkRead)
def read(slug: str, db: DbSessionDep) -> LinkRead:
    try:
        link = get_link(db, slug=slug)
    except LinkNotFound:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Link tidak ditemukan.",
        ) from None
    return LinkRead.from_link(link)
