"""Autenticación por API key."""

import secrets
from typing import Annotated

from fastapi import Depends, HTTPException
from fastapi.security import APIKeyHeader

from app.config import Settings, get_settings

api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)


def require_api_key(
    key: Annotated[str | None, Depends(api_key_header)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> None:
    """Deja pasar solo las peticiones que traen la clave correcta."""
    if not settings.api_key:
        raise HTTPException(503, "La API key no está configurada")
    if key is None or not secrets.compare_digest(
        key.encode(), settings.api_key.encode()
    ):
        raise HTTPException(401, "API key ausente o incorrecta")
