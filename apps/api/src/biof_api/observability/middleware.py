from __future__ import annotations

import logging
from collections.abc import Awaitable, Callable
from time import perf_counter
from uuid import uuid4

from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import Response

from biof_api.observability.metrics import REQUEST_COUNT, REQUEST_LATENCY

logger = logging.getLogger("biof.request")


class RequestMetricsMiddleware(BaseHTTPMiddleware):
    async def dispatch(
        self,
        request: Request,
        call_next: Callable[[Request], Awaitable[Response]],
    ) -> Response:
        request_id = str(uuid4())
        start = perf_counter()

        response = await call_next(request)

        elapsed = perf_counter() - start
        path = request.url.path
        method = request.method
        status = str(response.status_code)

        REQUEST_LATENCY.labels(method=method, path=path).observe(elapsed)
        REQUEST_COUNT.labels(method=method, path=path, status=status).inc()

        response.headers["X-Request-ID"] = request_id
        logger.info(
            "request_id=%s method=%s path=%s status=%s latency_ms=%s",
            request_id,
            method,
            path,
            status,
            int(elapsed * 1000),
        )
        return response
