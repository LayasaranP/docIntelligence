"""
Middleware base types and pipeline protocol.

Every middleware component in the gateway implements the ``Middleware``
protocol.  The pipeline composes them into a ``call_next`` chain that
processes ``GatewayRequest`` objects and returns ``GatewayResponse``
objects.
"""

from __future__ import annotations

import time
import uuid
from typing import Any, AsyncIterator, Protocol, runtime_checkable

from pydantic import BaseModel, Field


# ── Data classes flowing through the pipeline ─────────────────────────


class TokenUsage(BaseModel):
    """Token counts for a single request/response cycle."""
    input_tokens: int = 0
    output_tokens: int = 0
    cached_tokens: int = 0
    total_tokens: int = 0


class GatewayRequest(BaseModel):
    """Normalized request flowing through the middleware pipeline.

    Created once at ingress and enriched by each middleware layer.
    """

    request_id: str = Field(default_factory=lambda: uuid.uuid4().hex)
    tenant_id: str | None = None
    org_id: str | None = None
    api_key_id: str | None = None
    provider: str = ""
    model: str = ""
    messages: list[dict[str, Any]] = Field(default_factory=list)
    stream: bool = False
    max_tokens: int = 256
    temperature: float = 0.7
    top_p: float = 1.0
    metadata: dict[str, Any] = Field(default_factory=dict)
    created_at: float = Field(default_factory=time.time)

    # Internal bookkeeping — not serialized to providers.
    _pii_session_key: str | None = None
    _retry_count: int = 0
    _fallback_index: int = 0
    _is_idempotent: bool = True

    model_config = {"arbitrary_types_allowed": True, "populate_by_name": True}

    @property
    def id(self) -> str:
        return self.request_id

    @id.setter
    def id(self, value: str) -> None:
        self.request_id = value

    @property
    def context(self) -> dict[str, Any]:
        return self.metadata

    @context.setter
    def context(self, value: dict[str, Any]) -> None:
        self.metadata = value

    @property
    def endpoint_key(self) -> str:
        """Composite key identifying the target provider:model."""
        return f"{self.provider}:{self.model}"


class GatewayResponse(BaseModel):
    """Normalized response flowing through the middleware pipeline."""

    request_id: str = ""
    content: str | None = None
    # ``stream_iterator`` is set when the response is a streaming SSE.
    # It is consumed by the streaming interceptor / egress layer.
    stream_iterator: Any | None = Field(default=None, exclude=True)
    usage: TokenUsage = Field(default_factory=TokenUsage)
    provider: str = ""
    model: str = ""
    cached: bool = False
    latency_ms: float = 0.0
    metadata: dict[str, Any] = Field(default_factory=dict)

    model_config = {"arbitrary_types_allowed": True, "populate_by_name": True}

    @property
    def id(self) -> str:
        return self.request_id

    @id.setter
    def id(self, value: str) -> None:
        self.request_id = value



# ── Middleware protocol ───────────────────────────────────────────────

# Type alias for the ``call_next`` function.
CallNext = Any  # Callable[[GatewayRequest], Awaitable[GatewayResponse]]


@runtime_checkable
class Middleware(Protocol):
    """Protocol that every gateway middleware must satisfy.

    Implementations receive the current ``GatewayRequest`` and a
    ``call_next`` callable.  They may:

    - Inspect / modify the request.
    - Short-circuit by returning a ``GatewayResponse`` directly.
    - Delegate to the next middleware via ``await call_next(request)``.
    - Inspect / modify the response before returning it.
    """

    @property
    def name(self) -> str:
        """Unique human-readable middleware name."""
        ...

    @property
    def enabled(self) -> bool:
        """Whether this middleware is active."""
        ...

    async def process_request(
        self,
        request: GatewayRequest,
        call_next: CallNext,
    ) -> GatewayResponse:
        """Process a request through this middleware layer."""
        ...
