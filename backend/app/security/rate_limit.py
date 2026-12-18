import time
from collections import defaultdict, deque
from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse
from app.core.config import get_settings


class RateLimitMiddleware(BaseHTTPMiddleware):
    """Simple sliding-window per-client IP rate limiter."""

    def __init__(self, app):
        super().__init__(app)
        self.requests: dict[str, deque[float]] = defaultdict(deque)

    async def dispatch(self, request: Request, call_next) -> Response:
        if request.url.path in {"/health", "/api/health"}:
            return await call_next(request)

        settings = get_settings()
        limit = settings.rate_limit_requests_per_minute
        client_ip = request.client.host if request.client else "unknown"
        now = time.time()
        window_start = now - 60.0

        bucket = self.requests[client_ip]
        while bucket and bucket[0] < window_start:
            bucket.popleft()

        if len(bucket) >= limit:
            return JSONResponse(
                status_code=429,
                content={"detail": "Rate limit exceeded. Please retry shortly."},
            )

        bucket.append(now)
        return await call_next(request)
