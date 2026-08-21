from __future__ import annotations

import logging
from typing import Sequence, Optional

from llm_gateway.config.models import GuardrailPipelineConfig, GuardrailFailMode
from llm_gateway.middleware.base import Middleware, GatewayRequest, GatewayResponse, CallNext
from llm_gateway.errors.models import GatewayException, ProblemDetail
from llm_gateway.errors.codes import GatewayErrorCode
from llm_gateway.middleware.guardrails.base import Guardrail, GuardrailAction, GuardrailContext
from llm_gateway.middleware.guardrails.content_moderator import ContentModeratorGuardrail
from llm_gateway.middleware.guardrails.secret_detector import SecretDetectorGuardrail

logger = logging.getLogger(__name__)


class OutputGuardrailPipeline(Middleware):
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
            for entry in getattr(self.config, "output_guardrails", []):
                if not getattr(entry, "enabled", True):
                    continue
                name = getattr(entry, "name", "")
                cfg = getattr(entry, "config", {})
                if name == "content_moderator":
                    self.guardrails.append(ContentModeratorGuardrail(cfg))
                elif name == "secret_detector":
                    self.guardrails.append(SecretDetectorGuardrail(cfg))

    @property
    def name(self) -> str:
        return "output_guardrails"

    @property
    def enabled(self) -> bool:
        return getattr(self.config, "enabled", True)

    async def process_request(self, request: GatewayRequest, call_next: CallNext) -> GatewayResponse:
        return await self(request, call_next)

    async def __call__(self, request: GatewayRequest, call_next: CallNext) -> GatewayResponse:
        response = await call_next(request)

        if not self.enabled or not self.guardrails or not response or not response.content:
            return response

        context = GuardrailContext(
            request_id=getattr(request, "request_id", getattr(request, "id", "")),
            tenant_id=getattr(request, "tenant_id", None),
            provider=getattr(response, "provider", getattr(request, "provider", "")),
            model=getattr(response, "model", getattr(request, "model", "")),
            direction="output",
        )

        content = response.content

        for guardrail in self.guardrails:
            try:
                result = await guardrail.check(content, context)
                if result.action == GuardrailAction.BLOCK:
                    logger.warning(f"Guardrail {guardrail.name} blocked output: {result.reason}")
                    raise GatewayException(
                        ProblemDetail(
                            type=GatewayErrorCode.GUARDRAIL_VIOLATION.problem_type_uri,
                            title="Output Guardrail Violation",
                            status=400,
                            detail=f"Response blocked by output guardrail: {result.reason}",
                            code=GatewayErrorCode.GUARDRAIL_VIOLATION.value,
                            retryable=False,
                        )
                    )
                elif result.action in (GuardrailAction.REDACT, GuardrailAction.TRANSFORM):
                    if result.modified_content is not None:
                        content = result.modified_content
                elif result.action == GuardrailAction.ESCALATE:
                    logger.error(f"ESCALATION: Guardrail {guardrail.name} flagged output: {result.reason}")
            except GatewayException:
                raise
            except Exception as e:
                logger.error(f"Error executing output guardrail {guardrail.name}: {e}")
                if self.config.fail_mode == GuardrailFailMode.FAIL_CLOSED:
                    raise GatewayException(
                        ProblemDetail(
                            type=GatewayErrorCode.GUARDRAIL_VIOLATION.problem_type_uri,
                            title="Output Guardrail System Failure",
                            status=500,
                            detail="Output guardrail evaluation failed and fail-closed policy is active.",
                            code=GatewayErrorCode.GUARDRAIL_VIOLATION.value,
                            retryable=True,
                        )
                    )

        response.content = content
        return response
