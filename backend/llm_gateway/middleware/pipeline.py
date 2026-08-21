"""
Composable middleware pipeline.

Builds a ``call_next`` chain from registered middleware and dispatches
requests through it.  Supports per-tenant and per-route middleware
enablement.
"""

from __future__ import annotations

import logging
import time
from typing import Awaitable, Callable

from llm_gateway.config.models import GatewayConfig, MiddlewareEnablement
from llm_gateway.middleware.base import (
    CallNext,
    GatewayRequest,
    GatewayResponse,
    Middleware,
)

logger = logging.getLogger(__name__)


class MiddlewarePipeline:
    """Ordered, composable middleware chain.

    Middleware is registered with a *gate_key* matching a field on
    ``MiddlewareEnablement`` so it can be toggled per-tenant/per-route.

    Example::

        pipeline = MiddlewarePipeline(config)
        pipeline.add(rate_limiter_mw, gate_key="rate_limit")
        pipeline.add(pii_mw,          gate_key="pii_redaction")
        ...
        response = await pipeline.execute(request)
    """

    def __init__(self, config: GatewayConfig) -> None:
        self._config = config
        self._layers: list[tuple[str, Middleware]] = []
        self._terminal: CallNext | None = None

    def add(self, middleware: Middleware, *, gate_key: str = "") -> None:
        """Append *middleware* to the pipeline.

        Args:
            middleware: Middleware instance.
            gate_key:   Attribute name on ``MiddlewareEnablement`` that
                        controls whether this layer runs.  Empty string
                        means "always run".
        """
        self._layers.append((gate_key, middleware))

    def set_terminal(self, handler: CallNext) -> None:
        """Set the terminal handler (the actual provider dispatch).

        This is called when there are no more middleware layers left in
        the chain.
        """
        self._terminal = handler

    async def execute(self, request: GatewayRequest) -> GatewayResponse:
        """Run *request* through the full middleware chain."""
        enablement = self._config.for_tenant(request.tenant_id)
        chain = self._build_chain(enablement)
        return await chain(request)

    # ── Internal ──────────────────────────────────────────────────

    def _build_chain(
        self, enablement: MiddlewareEnablement,
    ) -> Callable[[GatewayRequest], Awaitable[GatewayResponse]]:
        """Build the ``call_next`` chain honouring *enablement* flags."""

        async def _terminal(req: GatewayRequest) -> GatewayResponse:
            if self._terminal is not None:
                return await self._terminal(req)
            # Safety net — should never happen in a configured gateway.
            return GatewayResponse(
                request_id=req.request_id,
                content="",
                provider=req.provider,
                model=req.model,
            )

        chain: Callable[[GatewayRequest], Awaitable[GatewayResponse]] = _terminal

        # Walk in reverse so the first-added middleware is outermost.
        for gate_key, middleware in reversed(self._layers):
            if not middleware.enabled:
                continue
            if gate_key and not getattr(enablement, gate_key, True):
                continue

            # Capture current chain in closure.
            chain = _make_layer(middleware, chain)

        return chain


def _make_layer(
    mw: Middleware,
    next_fn: Callable[[GatewayRequest], Awaitable[GatewayResponse]],
) -> Callable[[GatewayRequest], Awaitable[GatewayResponse]]:
    """Create a closure that wraps *mw* around *next_fn*."""

    async def _layer(request: GatewayRequest) -> GatewayResponse:
        start = time.perf_counter()
        try:
            response = await mw.process_request(request, next_fn)
        except Exception:
            elapsed_ms = (time.perf_counter() - start) * 1000
            logger.error(
                "Middleware %s raised after %.2f ms",
                mw.name, elapsed_ms,
                exc_info=True,
            )
            raise
        else:
            elapsed_ms = (time.perf_counter() - start) * 1000
            if elapsed_ms > 5.0:
                logger.warning(
                    "Middleware %s took %.2f ms (exceeds 5 ms budget)",
                    mw.name, elapsed_ms,
                )
            return response

    return _layer
