from datetime import timedelta

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from .config import get_settings
from .models import Link
from .utils import generate_slug, utcnow


class LinkExpired(Exception):
    """Link sudah kadaluarsa."""


class SlugAlreadyExists(Exception):
    """Slug sudah ada di database."""


class LinkNotFound(Exception):
    """Link tidak ditemukan di database."""


def create_link(
    db: Session,
    *,
    target_url: str,
    slug: str | None = None,
    expires_in_days: int | None = None,
) -> Link:
    if slug is None:
        for _ in range(10):
            candidate = generate_slug(get_settings().default_slug_length)
            if db.scalar(select(Link.id).where(Link.slug == candidate)) is None:
                slug = candidate
                break
            else:
                raise RuntimeError("Gagal membuat slug unik, coba lagi.")

    expires_at = (
        utcnow() + timedelta(days=expires_in_days)
        if expires_in_days is not None
        else None
    )
    link = Link(target_url=target_url, slug=slug, expires_at=expires_at)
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
    if link.expires_at is not None and link.expires_at <= utcnow():
        raise LinkExpired(f"Link dengan slug '{slug}' sudah kadaluarsa.")
    link.clicks += 1
    db.commit()
    db.refresh(link)
    return link


def list_links(db: Session, *, limit: int = 50, offset: int = 0) -> list[Link]:
    stmt = select(Link).order_by(Link.created_at.desc()).limit(limit).offset(offset)
    return list(db.scalars(stmt))


def delete_link(db: Session, *, slug: str) -> None:
    link = get_link(db, slug=slug)
    db.delete(link)
    db.commit()
