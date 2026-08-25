"""Shared auth dependency for the service."""
from fastapi import Header, HTTPException

from app.settings import get_settings


def require_api_key(x_api_key: str = Header(default="")) -> None:
    settings = get_settings()
    if x_api_key != settings.internal_api_key:
        raise HTTPException(status_code=401, detail="missing or invalid API key")
