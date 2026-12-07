import secrets
from typing import Annotated

from fastapi import Depends, Header, HTTPException, status

from .config import get_settings


def is_valid_api_key(candidate: str | None) -> bool:
    """Cek API Key. Kalau SHORTENER_API_KEY kosong, Auth dimatikan (mode dev)."""
    expected = get_settings().api_key
    if not expected:
        return True
    return candidate is not None and secrets.compare_digest(candidate, expected)


def require_api_key(
    x_api_key: Annotated[str | None, Header()] = None,
) -> None:
    if not is_valid_api_key(x_api_key):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="API key tidak valid.",
            headers={"WWW-Authenticate": "Apikey"},
        )


apiKeyDep = Annotated[None, Depends(require_api_key)]
