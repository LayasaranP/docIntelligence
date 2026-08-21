"""
Tenant-specific policy engine guardrail.

Enforces custom tenant/organization policies defined in configuration.
"""

from __future__ import annotations

import logging
import re
from typing import Any

from llm_gateway.middleware.guardrails.base import (
    Guardrail,
    GuardrailAction,
    GuardrailContext,
    GuardrailResult,
)

logger = logging.getLogger(__name__)


class PolicyEngine:
    """Tenant-specific policy enforcement guardrail.

    Evaluates content against configurable policy rules defined per
    tenant or globally.  Rules are simple keyword/regex deny-lists that
    can be extended without code changes.

    Config dictionary keys:
        ``denied_topics``   – list of regex patterns that are forbidden.
        ``max_prompt_chars`` – maximum allowed prompt length.
        ``required_disclaimers`` – list of strings that must be present.
    """

    def __init__(self, config: dict[str, Any] | None = None) -> None:
        cfg = config or {}
        self._denied_topics: list[re.Pattern[str]] = [
            re.compile(p, re.IGNORECASE)
            for p in cfg.get("denied_topics", [])
        ]
        self._max_prompt_chars: int | None = cfg.get("max_prompt_chars")
        self._required_disclaimers: list[str] = cfg.get(
            "required_disclaimers", [],
        )

    @property
    def name(self) -> str:
        return "policy_engine"

    async def check(
        self,
        content: str,
        context: GuardrailContext,
    ) -> GuardrailResult:
        """Evaluate *content* against tenant policies."""
        # ── Denied topics ─────────────────────────────────────────
        for pattern in self._denied_topics:
            match = pattern.search(content)
            if match:
                return GuardrailResult(
                    action=GuardrailAction.BLOCK,
                    reason=f"Content matches denied topic pattern: {pattern.pattern!r}",
                    modified_content=None,
                    confidence=0.95,
                    guardrail_name=self.name,
                )

        # ── Max prompt length ─────────────────────────────────────
        if self._max_prompt_chars is not None and len(content) > self._max_prompt_chars:
            return GuardrailResult(
                action=GuardrailAction.BLOCK,
                reason=(
                    f"Content exceeds maximum allowed length "
                    f"({len(content)} > {self._max_prompt_chars} chars)"
                ),
                modified_content=None,
                confidence=1.0,
                guardrail_name=self.name,
            )

        # ── Required disclaimers ──────────────────────────────────
        for disclaimer in self._required_disclaimers:
            if disclaimer.lower() not in content.lower():
                return GuardrailResult(
                    action=GuardrailAction.BLOCK,
                    reason=f"Required disclaimer missing: {disclaimer!r}",
                    modified_content=None,
                    confidence=1.0,
                    guardrail_name=self.name,
                )

        return GuardrailResult(
            action=GuardrailAction.ALLOW,
            reason=None,
            modified_content=None,
            confidence=1.0,
            guardrail_name=self.name,
        )
