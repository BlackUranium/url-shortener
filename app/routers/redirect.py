from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session

from ..database import get_db
from ..services import LinkExpired, LinkNotFound, resolve_link

router = APIRouter(tags=["redirect"])

DbSessionDep = Annotated[Session, Depends(get_db)]


@router.get("/{slug}", status_code=status.HTTP_307_TEMPORARY_REDIRECT)
def redirect_to_target(slug: str, db: DbSessionDep) -> RedirectResponse:
    try:
        link = resolve_link(db, slug=slug)
    except LinkNotFound:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Link tidak ditemukan.",
        ) from None
    except LinkExpired:
        raise HTTPException(
            status_code=status.HTTP_410_GONE,
            detail="Link sudah kadaluarsa.",
        ) from None
    return RedirectResponse(
        url=link.target_url,
        status_code=status.HTTP_307_TEMPORARY_REDIRECT,
    )
