import secrets
import string
from datetime import UTC, datetime

ALPHABET = string.ascii_letters + string.digits


def utcnow() -> datetime:
    """Waktu UTC tanpa Timezone, supaya konsisten disimpan di SQLite."""
    return datetime.now(UTC).replace(tzinfo=None)


def generate_slug(length: int) -> str:
    """Buat Slug Acak yang aman dipakai di URL."""
    return "".join(secrets.choice(ALPHABET) for _ in range(length))
