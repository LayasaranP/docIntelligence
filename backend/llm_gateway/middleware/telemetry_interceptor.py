"""
Telemetry interceptor middleware.

Collects per-request metrics and emits them to the async telemetry
pipeline without blocking the response path.
"""

from __future__ import annotations

import logging
import time
from typing import Any

from llm_gateway.middleware.base import (
    CallNext,
    GatewayRequest,
    GatewayResponse,
)

logger = logging.getLogger(__name__)


class TelemetryInterceptorMiddleware:
    """Wraps the request lifecycle to collect and emit telemetry.

    This middleware is typically placed as the outermost layer so it
    can measure total gateway latency.  It emits a ``TelemetryEvent``
    to the ``TelemetryProducer`` after the response is ready.

    The telemetry producer's ``emit()`` method is non-blocking so
    this middleware does not add observable latency.
    """

    def __init__(
        self,
        producer: Any,  # TelemetryProducer (protocol)
        *,
        enabled: bool = True,
    ) -> None:
        self._producer = producer
        self._enabled = enabled

    @property
    def name(self) -> str:
        return "telemetry"

    @property
    def enabled(self) -> bool:
        return self._enabled

    async def process_request(
        self,
        request: GatewayRequest,
        call_next: CallNext,
    ) -> GatewayResponse:
        start = time.perf_counter()
        error_category: str | None = None

        try:
            response = await call_next(request)
        except Exception as exc:
            elapsed_ms = (time.perf_counter() - start) * 1000
            error_category = type(exc).__name__
            await self._emit(request, None, elapsed_ms, error_category)
            raise

        elapsed_ms = (time.perf_counter() - start) * 1000
        await self._emit(request, response, elapsed_ms, error_category)
        return response

    async def _emit(
        self,
        request: GatewayRequest,
        response: GatewayResponse | None,
        latency_ms: float,
        error_category: str | None,
    ) -> None:
        """Build and emit a telemetry event (non-blocking)."""
        try:
            # Lazy import to avoid circular deps.
            from llm_gateway.telemetry.models import TelemetryEvent

            event = TelemetryEvent(
                request_id=request.request_id,
                tenant_id=request.tenant_id or "",
                api_key_hash=request.api_key_id or "",
                provider=response.provider if response else request.provider,
                model=response.model if response else request.model,
                input_tokens=response.usage.input_tokens if response else 0,
                output_tokens=response.usage.output_tokens if response else 0,
                cached_tokens=response.usage.cached_tokens if response else 0,
                total_tokens=response.usage.total_tokens if response else 0,
                cost_usd=request.metadata.get("cost_usd", 0.0),
                latency_ms=latency_ms,
                ttft_ms=request.metadata.get("ttft_ms", 0.0),
                itl_ms=request.metadata.get("itl_ms", 0.0),
                retry_count=request.metadata.get("retry_count", 0),
                fallback_path=request.metadata.get("fallback_path", ""),
                cache_hit=response.cached if response else False,
                guardrail_outcomes=request.metadata.get("guardrail_outcomes", []),
                error_category=error_category or "",
                circuit_state=request.metadata.get("circuit_state", ""),
            )
            await self._producer.emit(event)
        except Exception:
            logger.debug(
                "Failed to emit telemetry for request %s",
                request.request_id,
                exc_info=True,
            )
