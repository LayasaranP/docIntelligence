from __future__ import annotations

import logging
from typing import Sequence, Optional

from llm_gateway.config.models import GuardrailPipelineConfig, GuardrailFailMode
from llm_gateway.middleware.base import Middleware, GatewayRequest, GatewayResponse, CallNext
from llm_gateway.errors.models import GatewayException, ProblemDetail
from llm_gateway.errors.codes import GatewayErrorCode
from llm_gateway.middleware.guardrails.base import Guardrail, GuardrailAction, GuardrailContext
from llm_gateway.middleware.guardrails.prompt_injection import PromptInjectionGuardrail
from llm_gateway.middleware.guardrails.content_moderator import ContentModeratorGuardrail
from llm_gateway.middleware.guardrails.secret_detector import SecretDetectorGuardrail

logger = logging.getLogger(__name__)


class InputGuardrailPipeline(Middleware):
    def __init__(
        self,
        config: Optional[GuardrailPipelineConfig] = None,
        guardrails: Optional[Sequence[Guardrail]] = None,
    ):
        self.config = config or GuardrailPipelineConfig()
        if guardrails is not None:
            self.guardrails = list(guardrails)
        else:
            self.guardrails = []
            for entry in getattr(self.config, "input_guardrails", []):
                if not getattr(entry, "enabled", True):
                    continue
                name = getattr(entry, "name", "")
                cfg = getattr(entry, "config", {})
                if name == "prompt_injection":
                    self.guardrails.append(PromptInjectionGuardrail(cfg))
                elif name == "content_moderator":
                    self.guardrails.append(ContentModeratorGuardrail(cfg))
                elif name == "secret_detector":
                    self.guardrails.append(SecretDetectorGuardrail(cfg))

    @property
    def name(self) -> str:
        return "input_guardrails"

    @property
    def enabled(self) -> bool:
        return getattr(self.config, "enabled", True)

    async def process_request(self, request: GatewayRequest, call_next: CallNext) -> GatewayResponse:
        return await self(request, call_next)

    async def __call__(self, request: GatewayRequest, call_next: CallNext) -> GatewayResponse:
        if not self.enabled or not self.guardrails:
            return await call_next(request)

        context = GuardrailContext(
            request_id=getattr(request, "request_id", getattr(request, "id", "")),
            tenant_id=getattr(request, "tenant_id", None),
            provider=getattr(request, "provider", ""),
            model=getattr(request, "model", ""),
            direction="input",
        )

        for msg in getattr(request, "messages", []):
            content = msg.get("content") if isinstance(msg, dict) else getattr(msg, "content", None)
            if not content or not isinstance(content, str):
                continue

            for guardrail in self.guardrails:
                try:
                    result = await guardrail.check(content, context)
                    if result.action == GuardrailAction.BLOCK:
                        logger.warning(f"Guardrail {guardrail.name} blocked input: {result.reason}")
                        raise GatewayException(
                            ProblemDetail(
                                type=GatewayErrorCode.GUARDRAIL_VIOLATION.problem_type_uri,
                                title="Guardrail Violation",
                                status=400,
                                detail=f"Request blocked by guardrail: {result.reason}",
                                code=GatewayErrorCode.GUARDRAIL_VIOLATION.value,
                                retryable=False,
                            )
                        )
                    elif result.action in (GuardrailAction.REDACT, GuardrailAction.TRANSFORM):
                        if result.modified_content is not None:
                            content = result.modified_content
                            if isinstance(msg, dict):
                                msg["content"] = content
                            else:
                                msg.content = content
                    elif result.action == GuardrailAction.ESCALATE:
                        logger.error(f"ESCALATION: Guardrail {guardrail.name} flagged input: {result.reason}")
                except GatewayException:
                    raise
                except Exception as e:
                    logger.error(f"Error executing guardrail {guardrail.name}: {e}")
                    if self.config.fail_mode == GuardrailFailMode.FAIL_CLOSED:
                        raise GatewayException(
                            ProblemDetail(
                                type=GatewayErrorCode.GUARDRAIL_VIOLATION.problem_type_uri,
                                title="Guardrail System Failure",
                                status=500,
                                detail="Guardrail evaluation failed and fail-closed policy is active.",
                                code=GatewayErrorCode.GUARDRAIL_VIOLATION.value,
                                retryable=True,
                            )
                        )

        return await call_next(request)
