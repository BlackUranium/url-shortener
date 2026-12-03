from datetime import datetime

from pydantic import BaseModel, Field, HttpUrl

from .config import get_settings
from .models import Link


class LinkCreate(BaseModel):
    url: HttpUrl
    slug: str | None = Field(
        default=None,
        min_length=3,
        max_length=32,
        pattern=r"^[A-Za-z0-9_-]+$",
    )


class LinkRead(BaseModel):
    slug: str
    short_url: str
    target_url: str
    clicks: int
    created_at: datetime
    expires_at: datetime | None

    @classmethod
    def from_link(cls, link: Link) -> "LinkRead":
        base_url = get_settings().base_url.rstrip("/")
        return cls(
            slug=link.slug,
            short_url=f"{base_url}/{link.slug}",
            target_url=link.target_url,
            clicks=link.clicks,
            created_at=link.created_at,
            expires_at=link.expires_at,
        )
