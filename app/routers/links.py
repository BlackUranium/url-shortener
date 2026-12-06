from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy.orm import Session

from ..config import get_settings
from ..database import get_db
from ..qr import make_qr_png
from ..schemas import LinkCreate, LinkRead
from ..security import apiKeyDep
from ..services import (
    LinkNotFound,
    SlugAlreadyExists,
    create_link,
    delete_link,
    get_link,
    list_links,
)

router = APIRouter(prefix="/api/links", tags=["links"])

DbSessionDep = Annotated[Session, Depends(get_db)]


@router.post("", response_model=LinkRead, status_code=status.HTTP_201_CREATED)
def create(payload: LinkCreate, db: DbSessionDep, _: apiKeyDep) -> LinkRead:
    try:
        link = create_link(
            db,
            target_url=str(payload.url),
            slug=payload.slug,
            expires_in_days=payload.expires_in_days,
        )
    except SlugAlreadyExists:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Slug sudah ada.",
        ) from None
    return LinkRead.from_link(link)


@router.get("", response_model=list[LinkRead])
def list_all(
    db: DbSessionDep,
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> list[LinkRead]:
    links = list_links(db, limit=limit, offset=offset)
    return [LinkRead.from_link(link) for link in links]


@router.get("/{slug}/qr")
def qr_code(slug: str, db: DbSessionDep) -> Response:
    try:
        link = get_link(db, slug=slug)
    except LinkNotFound:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Link tidak ditemukan.",
        ) from None

    short_url = f"{get_settings().base_url.rstrip('/')}/{link.slug}"
    png = make_qr_png(short_url)

    return Response(
        content=png, media_type="image/png", headers={"Content-Disposition": f'inline; filename="{slug}.png"'}
    )


@router.delete("/{slug}", status_code=status.HTTP_204_NO_CONTENT)
def remove(slug: str, db: DbSessionDep, _: apiKeyDep) -> Response:
    try:
        delete_link(db, slug=slug)
    except LinkNotFound:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Link tidak ditemukan.",
        ) from None
    return Response(status_code=status.HTTP_204_NO_CONTENT)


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
