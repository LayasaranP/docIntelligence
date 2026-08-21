"""
Gateway error taxonomy.

Provider-agnostic error codes covering every failure mode the gateway
can encounter.  Each code maps to a stable, documented problem type URI
so clients can programmatically handle errors without parsing human-
readable strings.
"""

from __future__ import annotations

from enum import Enum


class GatewayErrorCode(str, Enum):
    """Canonical error codes for the LLM Gateway.

    Every gateway error is assigned exactly one of these codes.  The
    ``value`` is used as the ``code`` field in RFC 7807 Problem Detail
    responses and doubles as a machine-readable error identifier.
    """

    # ── Authentication / Authorization ────────────────────────────
    AUTHENTICATION_FAILED = "AUTHENTICATION_FAILED"
    AUTHORIZATION_FAILED = "AUTHORIZATION_FAILED"

    # ── Rate Limiting ─────────────────────────────────────────────
    UPSTREAM_RATE_LIMIT = "UPSTREAM_RATE_LIMIT"
    GATEWAY_RATE_LIMIT = "GATEWAY_RATE_LIMIT"

    # ── Budget ────────────────────────────────────────────────────
    BUDGET_EXCEEDED = "BUDGET_EXCEEDED"

    # ── Input / Validation ────────────────────────────────────────
    VALIDATION_ERROR = "VALIDATION_ERROR"
    CONTEXT_LENGTH_EXCEEDED = "CONTEXT_LENGTH_EXCEEDED"

    # ── Provider Errors ───────────────────────────────────────────
    PROVIDER_CLIENT_ERROR = "PROVIDER_CLIENT_ERROR"
    PROVIDER_SERVER_ERROR = "PROVIDER_SERVER_ERROR"
    UPSTREAM_TIMEOUT = "UPSTREAM_TIMEOUT"
    NETWORK_ERROR = "NETWORK_ERROR"

    # ── Circuit Breaker ───────────────────────────────────────────
    CIRCUIT_OPEN = "CIRCUIT_OPEN"

    # ── Guardrails ────────────────────────────────────────────────
    GUARDRAIL_VIOLATION = "GUARDRAIL_VIOLATION"

    # ── Internal ──────────────────────────────────────────────────
    INTERNAL_ERROR = "INTERNAL_ERROR"

    # ── Fallback Exhausted ────────────────────────────────────────
    ALL_PROVIDERS_FAILED = "ALL_PROVIDERS_FAILED"

    @property
    def problem_type_uri(self) -> str:
        """RFC 7807 ``type`` URI for this error code."""
        slug = self.value.lower().replace("_", "-")
        return f"https://gateway.example.com/problems/{slug}"

    @property
    def default_status(self) -> int:
        """Default HTTP status code for this error code."""
        return _STATUS_MAP.get(self, 500)

    @property
    def retryable(self) -> bool:
        """Whether clients should consider retrying on this error."""
        return self in _RETRYABLE_CODES

    @property
    def default_title(self) -> str:
        """Human-readable one-line title."""
        return _TITLE_MAP.get(self, "Internal Gateway Error")


# ── Lookup tables ────────────────────────────────────────────────────

_STATUS_MAP: dict[GatewayErrorCode, int] = {
    GatewayErrorCode.AUTHENTICATION_FAILED: 401,
    GatewayErrorCode.AUTHORIZATION_FAILED: 403,
    GatewayErrorCode.UPSTREAM_RATE_LIMIT: 429,
    GatewayErrorCode.GATEWAY_RATE_LIMIT: 429,
    GatewayErrorCode.BUDGET_EXCEEDED: 429,
    GatewayErrorCode.VALIDATION_ERROR: 400,
    GatewayErrorCode.CONTEXT_LENGTH_EXCEEDED: 400,
    GatewayErrorCode.PROVIDER_CLIENT_ERROR: 400,
    GatewayErrorCode.PROVIDER_SERVER_ERROR: 502,
    GatewayErrorCode.UPSTREAM_TIMEOUT: 504,
    GatewayErrorCode.NETWORK_ERROR: 502,
    GatewayErrorCode.CIRCUIT_OPEN: 503,
    GatewayErrorCode.GUARDRAIL_VIOLATION: 400,
    GatewayErrorCode.INTERNAL_ERROR: 500,
    GatewayErrorCode.ALL_PROVIDERS_FAILED: 502,
}

_RETRYABLE_CODES: frozenset[GatewayErrorCode] = frozenset({
    GatewayErrorCode.UPSTREAM_RATE_LIMIT,
    GatewayErrorCode.GATEWAY_RATE_LIMIT,
    GatewayErrorCode.PROVIDER_SERVER_ERROR,
    GatewayErrorCode.UPSTREAM_TIMEOUT,
    GatewayErrorCode.NETWORK_ERROR,
    GatewayErrorCode.CIRCUIT_OPEN,
    GatewayErrorCode.ALL_PROVIDERS_FAILED,
})

_TITLE_MAP: dict[GatewayErrorCode, str] = {
    GatewayErrorCode.AUTHENTICATION_FAILED: "Authentication Failed",
    GatewayErrorCode.AUTHORIZATION_FAILED: "Authorization Failed",
    GatewayErrorCode.UPSTREAM_RATE_LIMIT: "Upstream Rate Limit",
    GatewayErrorCode.GATEWAY_RATE_LIMIT: "Gateway Rate Limit Exceeded",
    GatewayErrorCode.BUDGET_EXCEEDED: "Budget Limit Exceeded",
    GatewayErrorCode.VALIDATION_ERROR: "Validation Error",
    GatewayErrorCode.CONTEXT_LENGTH_EXCEEDED: "Context Length Exceeded",
    GatewayErrorCode.PROVIDER_CLIENT_ERROR: "Provider Client Error",
    GatewayErrorCode.PROVIDER_SERVER_ERROR: "Provider Server Error",
    GatewayErrorCode.UPSTREAM_TIMEOUT: "Upstream Timeout",
    GatewayErrorCode.NETWORK_ERROR: "Network Error",
    GatewayErrorCode.CIRCUIT_OPEN: "Circuit Breaker Open",
    GatewayErrorCode.GUARDRAIL_VIOLATION: "Guardrail Violation",
    GatewayErrorCode.INTERNAL_ERROR: "Internal Gateway Error",
    GatewayErrorCode.ALL_PROVIDERS_FAILED: "All Providers Failed",
}
