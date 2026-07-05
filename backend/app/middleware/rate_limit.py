import time
import logging
from collections import defaultdict
from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse

logger = logging.getLogger("ap_automation.rate_limit")

class RateLimitMiddleware(BaseHTTPMiddleware):
    """
    In-memory IP-based rate limiting middleware targeting document ingestion endpoints.
    Limits upload actions to 10 requests per minute per IP address.
    """
    def __init__(self, app, limit: int = 10, window_secs: int = 60):
        super().__init__(app)
        self.limit = limit
        self.window_secs = window_secs
        # Map of IP -> list of timestamps
        self.request_history = defaultdict(list)
        # Target endpoints to rate-limit (ingestion endpoints)
        self.target_paths = {"/ai/extract", "/extract-invoice", "/invoices/"}

    async def dispatch(self, request: Request, call_next) -> Response:
        import os
        if os.getenv("TESTING") == "True":
            return await call_next(request)

        # Rate limit only POST requests targeting document ingestion paths
        is_target = any(request.url.path.startswith(path) for path in self.target_paths) and request.method == "POST"
        
        if is_target:
            client_ip = request.client.host if request.client else "unknown"
            current_time = time.time()
            
            # Remove timestamps outside the sliding rate-limit window
            cutoff = current_time - self.window_secs
            self.request_history[client_ip] = [t for t in self.request_history[client_ip] if t > cutoff]
            
            if len(self.request_history[client_ip]) >= self.limit:
                logger.warning(f"Rate limit exceeded for client {client_ip} on path {request.url.path}")
                return JSONResponse(
                    status_code=429,
                    content={"detail": "Too many requests. Upload rate limit exceeded. Please try again later."}
                )
            
            # Record current request timestamp
            self.request_history[client_ip].append(current_time)
            
        return await call_next(request)
