"""
Authentication middleware.

Validates API keys from the ``X-API-KEY`` header and populates
``GatewayRequest.api_key_id`` for downstream middleware.
"""

from __future__ import annotations

import hashlib
import logging
from typing import Any, Awaitable, Callable

from llm_gateway.errors.codes import GatewayErrorCode
from llm_gateway.errors.models import GatewayException, ProblemDetail
from llm_gateway.middleware.base import (
    CallNext,
    GatewayRequest,
    GatewayResponse,
)

logger = logging.getLogger(__name__)

# Type alias for an async API key verifier.
# Returns (valid: bool, metadata: dict) where metadata can contain tenant_id, org_id, etc.
ApiKeyVerifier = Callable[[str], Awaitable[tuple[bool, dict[str, Any]]]]


class AuthenticationMiddleware:
    """Validates incoming API keys and enriches the request context.

    The actual key verification is delegated to a pluggable
    ``ApiKeyVerifier`` callable so the middleware stays decoupled
    from any particular database or auth backend.
    """

    def __init__(
        self,
        verifier: ApiKeyVerifier,
        *,
        enabled: bool = True,
    ) -> None:
        self._verifier = verifier
        self._enabled = enabled

    @property
    def name(self) -> str:
        return "authentication"

    @property
    def enabled(self) -> bool:
        return self._enabled

    async def process_request(
        self,
        request: GatewayRequest,
        call_next: CallNext,
    ) -> GatewayResponse:
        api_key = request.metadata.get("api_key", "")

        if not api_key:
            raise GatewayException(ProblemDetail(
                type=GatewayErrorCode.AUTHENTICATION_FAILED.problem_type_uri,
                title=GatewayErrorCode.AUTHENTICATION_FAILED.default_title,
                status=401,
                detail="Missing API key.  Provide it via the X-API-KEY header.",
                code=GatewayErrorCode.AUTHENTICATION_FAILED.value,
                retryable=False,
            ))

        try:
            valid, meta = await self._verifier(api_key)
        except Exception:
            logger.exception("API key verification failed")
            raise GatewayException(ProblemDetail(
                type=GatewayErrorCode.INTERNAL_ERROR.problem_type_uri,
                title="Authentication Service Unavailable",
                status=500,
                detail="Unable to verify API key at this time.",
                code=GatewayErrorCode.INTERNAL_ERROR.value,
                retryable=True,
            ))

        if not valid:
            raise GatewayException(ProblemDetail(
                type=GatewayErrorCode.AUTHENTICATION_FAILED.problem_type_uri,
                title=GatewayErrorCode.AUTHENTICATION_FAILED.default_title,
                status=401,
                detail="Invalid or expired API key.",
                code=GatewayErrorCode.AUTHENTICATION_FAILED.value,
                retryable=False,
            ))

        # Enrich request with identity information.
        request.api_key_id = hashlib.sha256(api_key.encode()).hexdigest()[:16]
        request.tenant_id = meta.get("tenant_id", request.tenant_id)
        request.org_id = meta.get("org_id", request.org_id)

        return await call_next(request)
