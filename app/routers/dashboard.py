import secrets
from pathlib import Path
from typing import Annotated

from fastapi import APIRouter, Depends, Form, Request, Response
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from pydantic import ValidationError
from sqlalchemy.orm import Session

from ..database import get_db
from ..schemas import LinkCreate, LinkRead
from ..security import is_valid_api_key
from ..services import SlugAlreadyExists, create_link, list_links

router = APIRouter(tags=["dashboard"])

DbSessionDep = Annotated[Session, Depends(get_db)]

TEMPLATES_DIR = Path(__file__).resolve().parent.parent.parent / "templates"
templates = Jinja2Templates(directory=str(TEMPLATES_DIR))


def current_csrf(request: Request) -> str:
    token = request.session.get("csrf")
    if token is None:
        token = secrets.token_urlsafe(32)
        request.session["csrf"] = token
    return token


def dashboard_context(request: Request, links: list[LinkRead], error: str | None = None) -> dict:
    return {
        "links": links,
        "total_links": len(links),
        "total_clicks": sum(link.clicks for link in links),
        "authed": bool(request.session.get("authed")),
        "csrf": current_csrf(request),
        "error": error,
    }


@router.get("/dashboard", response_class=HTMLResponse)
def dashboard(request: Request, db: DbSessionDep) -> HTMLResponse:
    links = [LinkRead.from_link(link) for link in list_links(db, limit=100)]
    return templates.TemplateResponse(
        request=request,
        name="dashboard.html",
        context=dashboard_context(request, links, request.query_params.get("error")),
    )


@router.get("/dashboard/login", response_class=HTMLResponse)
def login_page(request: Request) -> Response:
    if request.session.get("authed"):
        return RedirectResponse("/dashboard", status_code=303)
    return templates.TemplateResponse(
        request=request,
        name="login.html",
        context={"csrf": current_csrf(request), "error": None},
    )


@router.post("/dashboard/login")
def login(
    request: Request,
    api_key: Annotated[str, Form()],
    csrf: Annotated[str, Form()],
) -> Response:
    if csrf != request.session.get("csrf"):
        return templates.TemplateResponse(
            request=request,
            name="login.html",
            context={"csrf": current_csrf(request), "error": "sesi tidak valid, coba lagi."},
            status_code=403,
        )

    if not is_valid_api_key(api_key):
        return templates.TemplateResponse(
            request=request,
            name="login.html",
            context={"csrf": current_csrf(request), "error": "Api key salah."},
            status_code=401,
        )

    request.session["authed"] = True
    return RedirectResponse("/dashboard", status_code=303)


@router.post("/dashboard/logout")
def logout(request: Request) -> RedirectResponse:
    request.session.clear()
    return RedirectResponse("/dashboard", status_code=303)


@router.post("/dashboard/create")
def create_from_dashboard(
    request: Request,
    db: DbSessionDep,
    url: Annotated[str, Form()],
    slug: Annotated[str, Form()] = "",
    expires_in_days: Annotated[str, Form()] = "",
    csrf: Annotated[str, Form()] = "",
) -> RedirectResponse:
    if not request.session.get("authed"):
        return RedirectResponse("/dashboard/login", status_code=303)
    if csrf != request.session.get("csrf"):
        return RedirectResponse("/dashboard?error=sesi+tidak+valid", status_code=303)
    try:
        payload = LinkCreate(
            url=url,
            slug=slug or None,
            expires_in_days=int(expires_in_days) if expires_in_days else None,
        )
    except (ValidationError, ValueError):
        return RedirectResponse("/dashboard?error=Link+tidak+valid", status_code=303)

    try:
        create_link(
            db,
            target_url=str(payload.url),
            slug=payload.slug,
            expires_in_days=payload.expires_in_days,
        )
    except SlugAlreadyExists:
        return RedirectResponse("/dashboard?error=Slug+sudah+dipakai", status_code=303)
    return RedirectResponse("/dashboard", status_code=303)
