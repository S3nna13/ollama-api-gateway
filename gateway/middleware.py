"""Request logging middleware."""
import json
import logging
import time
import uuid

from fastapi import Request, Response

logger = logging.getLogger("gateway")


class RequestLoggingMiddleware:
    async def __call__(self, request: Request, call_next):
        request_id = str(uuid.uuid4())
        request.state.request_id = request_id
        start = time.time()
        response = await call_next(request)
        latency = (time.time() - start) * 1000
        log = {
            "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "method": request.method,
            "path": request.url.path,
            "status_code": response.status_code,
            "response_time_ms": round(latency, 2),
            "client_ip": request.client.host if request.client else "",
            "request_id": request_id,
        }
        logger.info(json.dumps(log))
        response.headers["X-Request-ID"] = request_id
        return response
