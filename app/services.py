from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from .config import get_settings
from .models import Link
from .utils import generate_slug


class SlugAlreadyExists(Exception):
    """Slug sudah ada di database."""


class LinkNotFound(Exception):
    """Link tidak ditemukan di database."""


def create_link(db: Session, *, target_url: str, slug: str | None = None) -> Link:
    if slug is None:
        for _ in range(10):
            candidate = generate_slug(get_settings().default_slug_length)
            if db.scalar(select(Link.id).where(Link.slug == candidate)) is None:
                slug = candidate
                break
            else:
                raise RuntimeError("Gagal membuat slug unik, coba lagi.")

    link = Link(target_url=target_url, slug=slug)
    db.add(link)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise SlugAlreadyExists(f"Slug '{slug}' sudah ada.") from exc
    db.refresh(link)
    return link


def get_link(db: Session, *, slug: str) -> Link:
    link = db.scalar(select(Link).where(Link.slug == slug))
    if link is None:
        raise LinkNotFound(f"Link dengan slug '{slug}' tidak ditemukan.")
    return link


def resolve_link(db: Session, *, slug: str) -> Link:
    """Ambil Link dari database dan tambahkan jumlah klik."""
    link = get_link(db, slug=slug)
    link.clicks += 1
    db.commit()
    return link
