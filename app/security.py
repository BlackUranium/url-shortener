import secrets
from typing import Annotated

from fastapi import Depends, Header, HTTPException, status

from .config import get_settings


def require_api_key(
    x_api_key: Annotated[str | None, Header()] = None,
) -> None:
    """Validasi header x-API-Key untuk endpoint tulis.
    kalau SHORTENER_API_KEY kosong, autentikasi dimatikan mode (development)."""
    expected = get_settings().api_key
    if not expected:
        return

    if x_api_key is None or not secrets.compare_digest(x_api_key, expected):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="API key tidak valid.",
            headers={"WWW-Authenticate": "ApiKey"},
        )


apiKeyDep = Annotated[None, Depends(require_api_key)]
