"""API key authentication."""
from fastapi import Header, HTTPException

from .config import settings


def validate_api_key(x_api_key: str = Header(...)) -> str:
    if not settings.api_keys_list:
        return x_api_key
    if x_api_key not in settings.api_keys_list:
        raise HTTPException(status_code=401, detail="Invalid or missing API key")
    return x_api_key
