from pathlib import Path
from typing import Annotated

from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from ..database import get_db
from ..schemas import LinkRead
from ..services import list_links

router = APIRouter(tags=["dashboard"])

DbSessionDep = Annotated[Session, Depends(get_db)]

TEMPLATES_DIR = Path(__file__).resolve().parent.parent.parent / "templates"
templates = Jinja2Templates(directory=str(TEMPLATES_DIR))


@router.get("/dashboard", response_class=HTMLResponse)
def dashboard(request: Request, db: DbSessionDep) -> HTMLResponse:
    links = [LinkRead.from_link(link) for link in list_links(db, limit=100)]
    return templates.TemplateResponse(
        request=request,
        name="dashboard.html",
        context={
            "links": links,
            "total_links": len(links),
            "total_clicks": sum(link.clicks for link in links),
        },
    )
