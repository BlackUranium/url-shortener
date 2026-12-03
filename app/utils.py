from datetime import UTC, datetime


def utcnow() -> datetime:
    """Waktu UTC tanpa Timezone, supaya konsisten disimpan di SQLite."""
    return datetime.now(UTC).replace(tzinfo=None)
