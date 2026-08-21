from __future__ import annotations

import re
from typing import ClassVar, Any, Dict

from llm_gateway.middleware.guardrails.base import Guardrail, GuardrailAction, GuardrailContext, GuardrailResult


class SecretDetectorGuardrail(Guardrail):
    """Guardrail to detect and redact secrets/credentials."""

    PATTERNS: ClassVar[Dict[str, re.Pattern]] = {
        "<SECRET:GITHUB_TOKEN>": re.compile(r"\bghp_[a-zA-Z0-9]{20,}\b"),
        "<SECRET:OPENAI_KEY>": re.compile(r"\bsk-[a-zA-Z0-9]{20,}\b"),
        "<SECRET:AWS_KEY>": re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
        "<SECRET:PRIVATE_KEY>": re.compile(r"-----BEGIN\s+PRIVATE\s+KEY-----"),
    }

    def __init__(self, config: dict[str, Any] | None = None):
        self.config = config or {}

    @property
    def name(self) -> str:
        return "secret_detector"

    async def check(self, content: str, context: GuardrailContext) -> GuardrailResult:
        modified = content
        found = False
        for placeholder, pattern in self.PATTERNS.items():
            if pattern.search(modified):
                found = True
                modified = pattern.sub(placeholder, modified)

        if found:
            return GuardrailResult(
                action=GuardrailAction.REDACT,
                reason="Detected and redacted secrets in content",
                modified_content=modified,
                confidence=1.0,
                guardrail_name=self.name,
            )
        return GuardrailResult(
            action=GuardrailAction.ALLOW,
            guardrail_name=self.name,
        )
