import re
from datetime import UTC, datetime

from pydantic import BaseModel, Field, HttpUrl, field_serializer, field_validator

from .config import RESERVED_SLUGS, get_settings
from .models import Link
from .utils import utcnow

SLUG_PATTERN = re.compile(r"^[A-Za-z0-9_-]{3,32}$")


class LinkCreate(BaseModel):
    url: HttpUrl
    slug: str | None = None
    expires_in_days: int | None = Field(default=None, ge=1, le=3650)

    @field_validator("slug")
    @classmethod
    def validate_slug(cls, value: str | None) -> str | None:
        if value is None:
            return None
        if not SLUG_PATTERN.match(value):
            raise ValueError(
                "Slug harus 3-32 karakter dan hanya berisi huruf, angka, '-' atau '_'."
            )
        if value.lower() in RESERVED_SLUGS:
            raise ValueError(f"Slug '{value}' tidak tersedia.")
        return value


class LinkRead(BaseModel):
    slug: str
    short_url: str
    target_url: str
    clicks: int
    created_at: datetime
    expires_at: datetime | None
    is_expired: bool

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
            is_expired=link.expires_at is not None and link.expires_at <= utcnow(),
        )

    @field_serializer("created_at", "expires_at")
    def serialize_datetime(self, value: datetime | None) -> str | None:
        if value is None:
            return None
        # Database menyimpan waktu UTC naif, jadi tambahkan penanda Z saat dikirim ke client.
        return value.replace(tzinfo=UTC).isoformat().replace("+00:00", "Z")
