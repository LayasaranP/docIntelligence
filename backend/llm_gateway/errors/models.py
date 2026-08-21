"""
RFC 7807 Problem Detail models.

Every error the gateway returns to clients is normalized into this
structure, regardless of which provider or internal component generated
the failure.
"""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class ProblemDetail(BaseModel):
    """RFC 7807 Problem Details response with gateway extensions.

    Reference: https://datatracker.ietf.org/doc/html/rfc7807

    Extensions beyond the standard:
    - ``code``:        Machine-readable ``GatewayErrorCode`` value.
    - ``provider``:    Upstream provider that generated the error (if any).
    - ``retryable``:   Hint for clients on whether retrying is reasonable.
    - ``retry_after``: Seconds to wait before retrying (when applicable).
    """

    # ── RFC 7807 standard fields ──────────────────────────────────
    type: str = Field(
        ...,
        description="URI reference identifying the problem type.",
    )
    title: str = Field(
        ...,
        description="Short, human-readable summary of the problem.",
    )
    status: int = Field(
        ...,
        ge=100,
        le=599,
        description="HTTP status code for this occurrence.",
    )
    detail: str = Field(
        default="",
        description="Human-readable explanation specific to this occurrence.",
    )
    instance: str = Field(
        default="",
        description="URI reference identifying this specific occurrence.",
    )

    # ── Gateway extensions ────────────────────────────────────────
    code: str = Field(
        ...,
        description="Machine-readable gateway error code.",
    )
    provider: str | None = Field(
        default=None,
        description="Provider that generated the upstream error.",
    )
    model: str | None = Field(
        default=None,
        description="Model identifier associated with the error.",
    )
    retryable: bool = Field(
        default=False,
        description="Whether the client should retry this request.",
    )
    retry_after: float | None = Field(
        default=None,
        ge=0,
        description="Seconds the client should wait before retrying.",
    )

    # ── Optional metadata ─────────────────────────────────────────
    extensions: dict[str, Any] = Field(
        default_factory=dict,
        description="Arbitrary additional context for debugging.",
    )

    model_config = {"populate_by_name": True}


class GatewayException(Exception):
    """Exception carrying a ``ProblemDetail`` payload.

    Raise this from any middleware or service layer to short-circuit
    the pipeline and return a normalized error response.
    """

    def __init__(self, problem: ProblemDetail) -> None:
        self.problem = problem
        super().__init__(problem.detail or problem.title)

    @property
    def status_code(self) -> int:
        return self.problem.status

    def __repr__(self) -> str:
        return (
            f"GatewayException(code={self.problem.code!r}, "
            f"status={self.problem.status})"
        )
