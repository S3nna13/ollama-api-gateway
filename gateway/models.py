"""Request/response models."""
from typing import Optional

from pydantic import BaseModel


class GenerateRequest(BaseModel):
    model: str = "llama3.1:8b"
    prompt: str
    stream: bool = False
    options: Optional[dict] = None


class ChatRequest(BaseModel):
    model: str = "llama3.1:8b"
    messages: list[dict]
    stream: bool = False


class EmbeddingsRequest(BaseModel):
    model: str = "nomic-embed-text"
    prompt: str


class UsageResponse(BaseModel):
    api_key: str
    total_requests: int
    total_tokens: int
    daily_requests: dict
