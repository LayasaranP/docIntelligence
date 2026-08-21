from __future__ import annotations

from enum import Enum
from typing import Protocol, runtime_checkable
from pydantic import BaseModel

class GuardrailAction(str, Enum):
    ALLOW = "ALLOW"
    BLOCK = "BLOCK"
    REDACT = "REDACT"
    TRANSFORM = "TRANSFORM"
    ESCALATE = "ESCALATE"

class GuardrailContext(BaseModel):
    request_id: str
    tenant_id: str
    provider: str
    model: str
    direction: str  # "input", "output", "streaming"

class GuardrailResult(BaseModel):
    action: GuardrailAction
    reason: str | None = None
    modified_content: str | None = None
    confidence: float = 1.0
    guardrail_name: str

@runtime_checkable
class Guardrail(Protocol):
    @property
    def name(self) -> str:
        ...

    async def check(self, content: str, context: GuardrailContext) -> GuardrailResult:
        ...
