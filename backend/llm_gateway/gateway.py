"""
LLM Gateway — FastAPI application entry point.

Assembles all middleware, routes, and lifecycle hooks into a
production-ready gateway application.
"""

from __future__ import annotations

import logging
import time
from contextlib import asynccontextmanager
from typing import Any, AsyncIterator

from fastapi import FastAPI, Request, Response
from fastapi.responses import JSONResponse, StreamingResponse

from llm_gateway.config.loader import load_config
from llm_gateway.config.models import GatewayConfig
from llm_gateway.cost.calculator import CostCalculator
from llm_gateway.cost.pricing_matrix import PricingMatrix
from llm_gateway.errors.codes import GatewayErrorCode
from llm_gateway.errors.models import GatewayException, ProblemDetail
from llm_gateway.errors.normalizer import create_default_normalizer
from llm_gateway.middleware.base import GatewayRequest, GatewayResponse, TokenUsage
from llm_gateway.middleware.pipeline import MiddlewarePipeline
from llm_gateway.routing.circuit_breaker import CircuitBreakerRegistry
from llm_gateway.routing.health_tracker import HealthTracker

logger = logging.getLogger(__name__)


def build_gateway(config: GatewayConfig | None = None) -> FastAPI:
    """Build and return the fully configured gateway application.

    Args:
        config: Gateway configuration.  Loaded from YAML if ``None``.

    Returns:
        Configured FastAPI application.
    """
    if config is None:
        config = load_config()

    # ── Shared infrastructure ─────────────────────────────────────
    error_normalizer = create_default_normalizer()
    circuit_registry = CircuitBreakerRegistry(config.circuit_breaker)
    health_tracker = HealthTracker()
    pricing_matrix = PricingMatrix(config.pricing)
    cost_calculator = CostCalculator(pricing_matrix)

    # ── Middleware pipeline ───────────────────────────────────────
    pipeline = MiddlewarePipeline(config)

    # NOTE: Individual middleware components are registered here.
    # Import and instantiate each middleware lazily to avoid import
    # errors when optional dependencies are missing.
    _register_middleware(pipeline, config, circuit_registry, health_tracker, cost_calculator)

    # ── Application lifecycle ─────────────────────────────────────

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        logger.info("LLM Gateway starting up")
        app.state.config = config
        app.state.pipeline = pipeline
        app.state.error_normalizer = error_normalizer
        app.state.circuit_registry = circuit_registry
        app.state.health_tracker = health_tracker
        app.state.pricing_matrix = pricing_matrix
        app.state.cost_calculator = cost_calculator
        yield
        logger.info("LLM Gateway shutting down")

    app = FastAPI(
        title="LLM Gateway",
        version="1.0.0",
        lifespan=lifespan,
    )

    # ── Exception handlers ────────────────────────────────────────

    @app.exception_handler(GatewayException)
    async def _gateway_exception_handler(
        request: Request, exc: GatewayException,
    ) -> JSONResponse:
        problem = exc.problem
        headers: dict[str, str] = {}
        if problem.retry_after is not None:
            headers["Retry-After"] = str(int(problem.retry_after))
        # Attach rate-limit headers from extensions if present.
        for hdr in ("X-RateLimit-Limit", "X-RateLimit-Remaining", "X-RateLimit-Reset"):
            val = problem.extensions.get(hdr)
            if val is not None:
                headers[hdr] = str(val)

        return JSONResponse(
            status_code=problem.status,
            content=problem.model_dump(exclude_none=True),
            headers=headers,
        )

    @app.exception_handler(Exception)
    async def _generic_exception_handler(
        request: Request, exc: Exception,
    ) -> JSONResponse:
        problem = error_normalizer.normalize(exc)
        logger.error("Unhandled exception: %s", exc, exc_info=True)
        return JSONResponse(
            status_code=problem.status,
            content=problem.model_dump(exclude_none=True),
        )

    # ── Routes ────────────────────────────────────────────────────

    @app.get("/v1/gateway/health")
    async def health_check() -> dict[str, Any]:
        return {
            "status": "ok",
            "timestamp": time.time(),
            "circuits": {
                k: v.state.value
                for k, v in circuit_registry._breakers.items()
            },
        }

    @app.post("/v1/chat/completions")
    async def chat_completions(request: Request) -> Response:
        """OpenAI-compatible chat completions endpoint."""
        body = await request.json()

        gw_request = GatewayRequest(
            provider=body.get("provider", "google"),
            model=body.get("model", "gemini-2.5-flash"),
            messages=body.get("messages", []),
            stream=body.get("stream", False),
            max_tokens=body.get("max_tokens", 256),
            temperature=body.get("temperature", 0.7),
            top_p=body.get("top_p", 1.0),
            metadata={
                "api_key": request.headers.get("x-api-key", ""),
                "raw_body": body,
            },
        )

        gw_response = await pipeline.execute(gw_request)

        if gw_request.stream and gw_response.stream_iterator is not None:
            return StreamingResponse(
                _sse_wrapper(gw_response.stream_iterator),
                media_type="text/event-stream",
                headers={
                    "Cache-Control": "no-cache",
                    "Connection": "keep-alive",
                    "X-Request-ID": gw_request.request_id,
                },
            )

        return JSONResponse(
            content={
                "id": gw_request.request_id,
                "object": "chat.completion",
                "model": gw_response.model,
                "provider": gw_response.provider,
                "choices": [
                    {
                        "index": 0,
                        "message": {
                            "role": "assistant",
                            "content": gw_response.content or "",
                        },
                        "finish_reason": "stop",
                    },
                ],
                "usage": {
                    "prompt_tokens": gw_response.usage.input_tokens,
                    "completion_tokens": gw_response.usage.output_tokens,
                    "total_tokens": gw_response.usage.total_tokens,
                },
                "cached": gw_response.cached,
                "latency_ms": round(gw_response.latency_ms, 2),
            },
            headers={"X-Request-ID": gw_request.request_id},
        )

    return app


async def _sse_wrapper(stream: AsyncIterator[str]) -> AsyncIterator[str]:
    """Wrap chunks into SSE ``data:`` frames."""
    async for chunk in stream:
        yield f"data: {chunk}\n\n"
    yield "data: [DONE]\n\n"


def _register_middleware(
    pipeline: MiddlewarePipeline,
    config: GatewayConfig,
    circuit_registry: CircuitBreakerRegistry,
    health_tracker: HealthTracker,
    cost_calculator: CostCalculator,
) -> None:
    """Register all middleware layers in the pipeline.

    Each middleware is guarded by its ``gate_key`` so it can be
    toggled per-tenant via ``MiddlewareEnablement``.
    """
    # Import middleware lazily to tolerate missing optional deps.
    try:
        from llm_gateway.middleware.authentication import AuthenticationMiddleware

        async def _noop_verifier(key: str) -> tuple[bool, dict[str, Any]]:
            return (True, {})

        pipeline.add(
            AuthenticationMiddleware(verifier=_noop_verifier),
            gate_key="",
        )
    except ImportError:
        logger.debug("Authentication middleware not available")

    try:
        from llm_gateway.middleware.tenant_resolver import TenantResolverMiddleware
        pipeline.add(
            TenantResolverMiddleware(config),
            gate_key="",
        )
    except ImportError:
        logger.debug("Tenant resolver not available")

    try:
        from llm_gateway.middleware.rate_limiter import RateLimiterMiddleware
        pipeline.add(
            RateLimiterMiddleware(config.rate_limit),
            gate_key="rate_limit",
        )
    except ImportError:
        logger.debug("Rate limiter not available")

    try:
        from llm_gateway.middleware.budget_governor import BudgetGovernorMiddleware
        pipeline.add(
            BudgetGovernorMiddleware(config.budget, cost_calculator=cost_calculator),
            gate_key="budget_governor",
        )
    except ImportError:
        logger.debug("Budget governor not available")

    try:
        from llm_gateway.middleware.pii_redactor import PIIRedactorMiddleware
        pipeline.add(
            PIIRedactorMiddleware(config.pii),
            gate_key="pii_redaction",
        )
    except ImportError:
        logger.debug("PII redactor not available")

    try:
        from llm_gateway.middleware.cache_interceptor import CacheInterceptorMiddleware
        # Cache engine would be injected here.
        pipeline.add(
            CacheInterceptorMiddleware(cache_engine=None, enabled=False),
            gate_key="semantic_cache",
        )
    except ImportError:
        logger.debug("Cache interceptor not available")


# ── Module-level convenience ──────────────────────────────────────────

app = build_gateway()
