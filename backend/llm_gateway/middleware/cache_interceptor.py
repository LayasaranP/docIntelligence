"""
Semantic cache interceptor middleware.

Wraps the existing ``SemanticCachingEngine`` to participate in the
middleware pipeline.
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


class CacheInterceptorMiddleware:
    """Middleware wrapping the semantic caching engine.

    On request:
    1. Builds a cache key from the prompt messages.
    2. Checks the semantic cache for a hit.
    3. On hit: returns the cached response immediately.
    4. On miss: delegates to the next middleware and caches the result.

    The ``cache_engine`` must implement ``get(prompt) -> str | None``
    and ``set(prompt, response) -> bool``.
    """

    def __init__(
        self,
        cache_engine: Any,
        *,
        enabled: bool = True,
    ) -> None:
        self._cache = cache_engine
        self._enabled = enabled

    @property
    def name(self) -> str:
        return "semantic_cache"

    @property
    def enabled(self) -> bool:
        return self._enabled

    async def process_request(
        self,
        request: GatewayRequest,
        call_next: CallNext,
    ) -> GatewayResponse:
        # Only cache non-streaming, deterministic requests.
        if request.stream or request.temperature > 0.0:
            return await call_next(request)

        prompt_text = self._extract_prompt(request)
        if not prompt_text:
            return await call_next(request)

        # ── Cache lookup ──────────────────────────────────────────
        try:
            start = time.perf_counter()
            cached = await self._cache.get(prompt_text)
            elapsed = (time.perf_counter() - start) * 1000

            if cached is not None:
                logger.debug(
                    "Cache HIT for request %s (%.2f ms)",
                    request.request_id, elapsed,
                )
                return GatewayResponse(
                    request_id=request.request_id,
                    content=str(cached),
                    provider=request.provider,
                    model=request.model,
                    cached=True,
                    latency_ms=elapsed,
                )
        except Exception:
            logger.warning(
                "Cache lookup failed for request %s",
                request.request_id,
                exc_info=True,
            )

        # ── Cache miss — delegate ─────────────────────────────────
        response = await call_next(request)

        # ── Cache the response asynchronously ─────────────────────
        if response.content and not response.cached:
            try:
                await self._cache.set(prompt_text, response.content)
            except Exception:
                logger.warning(
                    "Cache write failed for request %s",
                    request.request_id,
                    exc_info=True,
                )

        return response

    @staticmethod
    def _extract_prompt(request: GatewayRequest) -> str:
        """Build a cache key string from the request messages."""
        parts: list[str] = []
        for msg in request.messages:
            role = msg.get("role", "")
            content = msg.get("content", "")
            if content:
                parts.append(f"{role}:{content}")
        return "\n".join(parts)
