from __future__ import annotations

import re
from typing import ClassVar, Any

from llm_gateway.middleware.guardrails.base import Guardrail, GuardrailAction, GuardrailContext, GuardrailResult


class ContentModeratorGuardrail(Guardrail):
    """Guardrail to detect toxic content or keywords."""

    BLOCK_PATTERNS: ClassVar[list[re.Pattern]] = [
        re.compile(r"(?i)\bkill\s+all\b"),
        re.compile(r"(?i)\bhow\s+to\s+build\s+a\s+bomb\b"),
        re.compile(r"(?i)\bextremely\s+toxic\s+violent\s+attack\b"),
    ]

    REDACT_PATTERNS: ClassVar[list[re.Pattern]] = [
        re.compile(r"(?i)\bhate\s+speech\b"),
    ]

    def __init__(self, config: dict[str, Any] | None = None):
        self.config = config or {}

    @property
    def name(self) -> str:
        return "content_moderator"

    async def check(self, content: str, context: GuardrailContext) -> GuardrailResult:
        for pattern in self.BLOCK_PATTERNS:
            if pattern.search(content):
                return GuardrailResult(
                    action=GuardrailAction.BLOCK,
                    reason="Detected harmful or toxic content",
                    confidence=0.95,
                    guardrail_name=self.name,
                )

        modified = content
        redacted = False
        for pattern in self.REDACT_PATTERNS:
            if pattern.search(modified):
                redacted = True
                modified = pattern.sub("[REDACTED]", modified)

        if redacted:
            return GuardrailResult(
                action=GuardrailAction.REDACT,
                reason="Detected and redacted offensive keywords",
                modified_content=modified,
                confidence=0.9,
                guardrail_name=self.name,
            )

        return GuardrailResult(
            action=GuardrailAction.ALLOW,
            guardrail_name=self.name,
        )
