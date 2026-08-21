"""
Provider-agnostic error normalizer.

Maps provider-specific exceptions to the gateway's unified
``ProblemDetail`` model so callers never have to understand individual
provider error shapes.
"""

from __future__ import annotations

import logging
from typing import Any, Callable

from llm_gateway.errors.codes import GatewayErrorCode
from llm_gateway.errors.models import ProblemDetail

logger = logging.getLogger(__name__)

# Type alias for a function that maps an exception to a ProblemDetail.
ErrorMapper = Callable[[Exception, str | None], ProblemDetail | None]


class ErrorNormalizer:
    """Registry-based error normalizer.

    Provider adapters register their error-mapping functions at startup.
    When an exception is caught, the normalizer iterates registered
    mappers in priority order and returns the first successful mapping.
    A catch-all mapper handles anything that falls through.

    Example::

        normalizer = ErrorNormalizer()
        normalizer.register_mapper("groq", _map_groq_error, priority=10)
        normalizer.register_mapper("google", _map_google_error, priority=10)

        problem = normalizer.normalize(exc, provider="groq", request_id="abc")
    """

    def __init__(self) -> None:
        # (priority, name, mapper) — lower priority runs first.
        self._mappers: list[tuple[int, str, ErrorMapper]] = []

    def register_mapper(
        self,
        name: str,
        mapper: ErrorMapper,
        *,
        priority: int = 100,
    ) -> None:
        """Register a provider-specific error mapper.

        Args:
            name:     Human-readable name (e.g. "groq", "google").
            mapper:   Callable receiving ``(exception, provider_name)``
                      and returning a ``ProblemDetail`` or ``None``.
            priority: Lower runs first.  Built-in mappers use 10–50.
        """
        self._mappers.append((priority, name, mapper))
        self._mappers.sort(key=lambda t: t[0])

    def normalize(
        self,
        exc: Exception,
        *,
        provider: str | None = None,
        model: str | None = None,
        request_id: str = "",
    ) -> ProblemDetail:
        """Map *exc* to a ``ProblemDetail``.

        Tries each registered mapper in priority order.  Falls back to
        a generic transport / internal-error mapping if nothing matches.
        """
        for _prio, _name, mapper in self._mappers:
            try:
                result = mapper(exc, provider)
                if result is not None:
                    # Enrich with request-scoped context.
                    result.instance = f"/requests/{request_id}" if request_id else ""
                    result.provider = result.provider or provider
                    result.model = result.model or model
                    return result
            except Exception:  # noqa: BLE001
                logger.debug(
                    "Mapper %r raised while handling %r", _name, exc,
                    exc_info=True,
                )

        # ── Fallback: generic mapping ─────────────────────────────
        return self._generic_mapping(
            exc, provider=provider, model=model, request_id=request_id,
        )

    # ── Built-in generic mappers ──────────────────────────────────

    @staticmethod
    def _generic_mapping(
        exc: Exception,
        *,
        provider: str | None,
        model: str | None,
        request_id: str,
    ) -> ProblemDetail:
        exc_name = type(exc).__name__

        # Transport-level errors.
        if exc_name in {
            "TimeoutError", "TimeoutException", "ReadTimeout",
            "ConnectTimeout", "asyncio.TimeoutError",
        }:
            code = GatewayErrorCode.UPSTREAM_TIMEOUT
        elif exc_name in {
            "ConnectError", "ConnectionError", "ConnectionRefusedError",
            "ConnectionResetError", "OSError",
        }:
            code = GatewayErrorCode.NETWORK_ERROR
        else:
            code = GatewayErrorCode.INTERNAL_ERROR

        return ProblemDetail(
            type=code.problem_type_uri,
            title=code.default_title,
            status=code.default_status,
            detail=str(exc)[:500],
            instance=f"/requests/{request_id}" if request_id else "",
            code=code.value,
            provider=provider,
            model=model,
            retryable=code.retryable,
        )


# ── Built-in provider mappers ────────────────────────────────────────


def _map_groq_error(exc: Exception, provider: str | None) -> ProblemDetail | None:
    """Map Groq SDK exceptions to ProblemDetail."""
    exc_type = type(exc).__qualname__
    module = type(exc).__module__ or ""

    if "groq" not in module and "groq" not in exc_type.lower():
        return None

    status_code: int | None = getattr(exc, "status_code", None)
    retry_after: float | None = None

    # RateLimitError
    if "RateLimitError" in exc_type:
        code = GatewayErrorCode.UPSTREAM_RATE_LIMIT
        retry_after = _extract_retry_after(exc)
        return ProblemDetail(
            type=code.problem_type_uri,
            title=code.default_title,
            status=429,
            detail=str(exc)[:500],
            code=code.value,
            provider=provider or "groq",
            retryable=True,
            retry_after=retry_after,
        )

    if "APITimeoutError" in exc_type:
        code = GatewayErrorCode.UPSTREAM_TIMEOUT
        return ProblemDetail(
            type=code.problem_type_uri,
            title=code.default_title,
            status=504,
            detail=str(exc)[:500],
            code=code.value,
            provider=provider or "groq",
            retryable=True,
        )

    if "APIConnectionError" in exc_type:
        code = GatewayErrorCode.NETWORK_ERROR
        return ProblemDetail(
            type=code.problem_type_uri,
            title=code.default_title,
            status=502,
            detail=str(exc)[:500],
            code=code.value,
            provider=provider or "groq",
            retryable=True,
        )

    if "APIStatusError" in exc_type and status_code is not None:
        if status_code == 401:
            code = GatewayErrorCode.AUTHENTICATION_FAILED
        elif status_code == 403:
            code = GatewayErrorCode.AUTHORIZATION_FAILED
        elif status_code == 429:
            code = GatewayErrorCode.UPSTREAM_RATE_LIMIT
            retry_after = _extract_retry_after(exc)
        elif 400 <= status_code < 500:
            code = GatewayErrorCode.PROVIDER_CLIENT_ERROR
        else:
            code = GatewayErrorCode.PROVIDER_SERVER_ERROR

        return ProblemDetail(
            type=code.problem_type_uri,
            title=code.default_title,
            status=code.default_status,
            detail=str(exc)[:500],
            code=code.value,
            provider=provider or "groq",
            retryable=code.retryable,
            retry_after=retry_after,
        )

    return None


def _map_google_error(exc: Exception, provider: str | None) -> ProblemDetail | None:
    """Map Google Gen AI SDK exceptions to ProblemDetail."""
    exc_type = type(exc).__qualname__
    module = type(exc).__module__ or ""

    if "google" not in module:
        return None

    status_code: int | None = getattr(exc, "code", None)
    retry_after: float | None = None

    if status_code is None:
        return None

    if status_code == 429:
        code = GatewayErrorCode.UPSTREAM_RATE_LIMIT
        retry_after = _extract_retry_after(exc)
    elif status_code == 401:
        code = GatewayErrorCode.AUTHENTICATION_FAILED
    elif status_code == 403:
        code = GatewayErrorCode.AUTHORIZATION_FAILED
    elif status_code == 400:
        detail_lower = str(exc).lower()
        if "context" in detail_lower or "token" in detail_lower:
            code = GatewayErrorCode.CONTEXT_LENGTH_EXCEEDED
        else:
            code = GatewayErrorCode.PROVIDER_CLIENT_ERROR
    elif 400 <= status_code < 500:
        code = GatewayErrorCode.PROVIDER_CLIENT_ERROR
    elif status_code >= 500:
        code = GatewayErrorCode.PROVIDER_SERVER_ERROR
    else:
        return None

    return ProblemDetail(
        type=code.problem_type_uri,
        title=code.default_title,
        status=code.default_status,
        detail=str(exc)[:500],
        code=code.value,
        provider=provider or "google",
        retryable=code.retryable,
        retry_after=retry_after,
    )


def _extract_retry_after(exc: Exception) -> float | None:
    """Best-effort extraction of Retry-After from an exception."""
    try:
        response = getattr(exc, "response", None)
        if response is None:
            return None
        headers = getattr(response, "headers", None)
        if headers is None:
            return None
        value = headers.get("retry-after") or headers.get("Retry-After")
        if value is None:
            return None
        return max(0.0, float(value))
    except (TypeError, ValueError):
        return None


def create_default_normalizer() -> ErrorNormalizer:
    """Build an ``ErrorNormalizer`` with all built-in provider mappers."""
    normalizer = ErrorNormalizer()
    normalizer.register_mapper("groq", _map_groq_error, priority=10)
    normalizer.register_mapper("google", _map_google_error, priority=10)
    return normalizer
