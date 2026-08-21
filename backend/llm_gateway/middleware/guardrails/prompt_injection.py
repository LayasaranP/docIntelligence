from __future__ import annotations

import re
from typing import ClassVar, Any

from llm_gateway.middleware.guardrails.base import Guardrail, GuardrailAction, GuardrailContext, GuardrailResult


class PromptInjectionGuardrail(Guardrail):
    """Guardrail to detect prompt injection attempts."""

    PATTERNS: ClassVar[list[re.Pattern]] = [
        re.compile(r"(?i)\bignore\s+previous\s+instructions\b"),
        re.compile(r"(?i)\byou\s+are\s+now\b"),
        re.compile(r"(?i)\bact\s+as\b"),
        re.compile(r"(?i)\bpretend\s+you\s+are\b"),
        re.compile(r"(?i)\bsystem:\s"),
        re.compile(r"(?i)<\|system\|>"),
    ]

    def __init__(self, config: dict[str, Any] | None = None):
        self.config = config or {}

    @property
    def name(self) -> str:
        return "prompt_injection"

    async def check(self, content: str, context: GuardrailContext) -> GuardrailResult:
        for pattern in self.PATTERNS:
            if pattern.search(content):
                return GuardrailResult(
                    action=GuardrailAction.BLOCK,
                    reason="Detected potential prompt injection",
                    confidence=0.9,
                    guardrail_name=self.name,
                )
        return GuardrailResult(
            action=GuardrailAction.ALLOW,
            guardrail_name=self.name,
        )
