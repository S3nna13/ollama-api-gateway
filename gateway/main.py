"""FastAPI app for Ollama API Gateway."""
import logging
import time
import uuid

from fastapi import Depends, FastAPI, Header, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware

from .auth import validate_api_key
from .config import settings
from .middleware import RequestLoggingMiddleware
from .models import ChatRequest, EmbeddingsRequest, GenerateRequest, UsageResponse
from .proxy import proxy_chat, proxy_embeddings, proxy_generate, proxy_tags
from .rate_limiter import RateLimiter
from .usage_tracker import UsageTracker

logging.basicConfig(level=getattr(logging, settings.LOG_LEVEL), format="%(message)s")

app = FastAPI(title="Ollama API Gateway", version="1.0.0")
app.add_middleware(RequestLoggingMiddleware)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS.split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

rate_limiter = RateLimiter(settings.RATE_LIMIT_PER_MINUTE, settings.RATE_LIMIT_PER_DAY)
usage_tracker = UsageTracker()


@app.get("/gateway/health")
async def health():
    import httpx
    try:
        async with httpx.AsyncClient() as c:
            await c.get(f"{settings.OLLAMA_BASE_URL}/api/tags", timeout=5)
        ollama_status = "connected"
    except Exception:
        ollama_status = "disconnected"
    return {"status": "healthy", "ollama": ollama_status}


@app.post("/api/generate")
async def generate(req: GenerateRequest, api_key: str = Depends(validate_api_key)):
    request_id = str(uuid.uuid4())
    allowed, info = rate_limiter.is_allowed(api_key)
    if not allowed:
        raise HTTPException(status_code=429, detail=info, headers={"Retry-After": str(info.get("retry_after", 60))})

    body = req.model_dump()
    if body.get("stream"):
        return await proxy_generate(body, request_id)

    result, latency, headers = await proxy_generate(body, request_id)
    await usage_tracker.log_request(api_key, req.model, "/api/generate", 0, result.get("eval_count", 0), latency, 200)
    return result


@app.post("/api/chat")
async def chat(req: ChatRequest, api_key: str = Depends(validate_api_key)):
    request_id = str(uuid.uuid4())
    allowed, info = rate_limiter.is_allowed(api_key)
    if not allowed:
        raise HTTPException(status_code=429, detail=info)

    body = req.model_dump()
    if body.get("stream"):
        return await proxy_chat(body, request_id)

    result, latency, headers = await proxy_chat(body, request_id)
    await usage_tracker.log_request(api_key, req.model, "/api/chat", 0, result.get("eval_count", 0), latency, 200)
    return result


@app.get("/api/tags")
async def tags(api_key: str = Depends(validate_api_key)):
    request_id = str(uuid.uuid4())
    return await proxy_tags(request_id)


@app.post("/api/embeddings")
async def embeddings(req: EmbeddingsRequest, api_key: str = Depends(validate_api_key)):
    request_id = str(uuid.uuid4())
    allowed, info = rate_limiter.is_allowed(api_key)
    if not allowed:
        raise HTTPException(status_code=429, detail=info)

    body = req.model_dump()
    result = await proxy_embeddings(body, request_id)
    await usage_tracker.log_request(api_key, req.model, "/api/embeddings", 0, 0, 0, 200)
    return result


@app.get("/gateway/usage")
async def usage(api_key: str = Depends(validate_api_key)):
    since = time.time() - 86400
    stats = await usage_tracker.get_usage_by_key(api_key, since)
    return stats


@app.get("/gateway/usage/all")
async def usage_all(admin_key: str = Header(...)):
    if admin_key not in settings.api_keys_list:
        raise HTTPException(status_code=403, detail="Admin access required")
    since = time.time() - 86400
    return await usage_tracker.get_usage_summary(since)


@app.get("/gateway/models")
async def models(api_key: str = Depends(validate_api_key)):
    return await proxy_tags(str(uuid.uuid4()))
