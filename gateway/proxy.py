"""Ollama request proxying."""
import time

import httpx
from fastapi import HTTPException
from fastapi.responses import StreamingResponse

from .config import settings

client = httpx.AsyncClient(base_url=settings.OLLAMA_BASE_URL, timeout=120)


async def proxy_generate(body: dict, request_id: str):
    headers = {"X-Gateway-Request-ID": request_id}
    start = time.time()
    try:
        if body.get("stream"):
            resp = await client.post("/api/generate", json=body)
            latency = int((time.time() - start) * 1000)
            async def stream():
                async for chunk in resp.aiter_text():
                    yield chunk
            return StreamingResponse(stream(), media_type="application/x-ndjson", headers={"X-Gateway-Latency-Ms": str(latency), **headers})
        resp = await client.post("/api/generate", json=body)
        latency = int((time.time() - start) * 1000)
        return resp.json(), latency, headers
    except httpx.ConnectError:
        raise HTTPException(status_code=503, detail="Ollama is unavailable")


async def proxy_chat(body: dict, request_id: str):
    headers = {"X-Gateway-Request-ID": request_id}
    start = time.time()
    try:
        if body.get("stream"):
            resp = await client.post("/api/chat", json=body)
            latency = int((time.time() - start) * 1000)
            async def stream():
                async for chunk in resp.aiter_text():
                    yield chunk
            return StreamingResponse(stream(), media_type="application/x-ndjson", headers={"X-Gateway-Latency-Ms": str(latency), **headers})
        resp = await client.post("/api/chat", json=body)
        latency = int((time.time() - start) * 1000)
        return resp.json(), latency, headers
    except httpx.ConnectError:
        raise HTTPException(status_code=503, detail="Ollama is unavailable")


async def proxy_tags(request_id: str):
    headers = {"X-Gateway-Request-ID": request_id}
    resp = await client.get("/api/tags", headers=headers)
    return resp.json()


async def proxy_embeddings(body: dict, request_id: str):
    headers = {"X-Gateway-Request-ID": request_id}
    resp = await client.post("/api/embeddings", json=body, headers=headers)
    return resp.json()
