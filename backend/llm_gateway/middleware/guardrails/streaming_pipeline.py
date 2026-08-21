from __future__ import annotations

import asyncio
import logging
from typing import AsyncIterator, Sequence, List

from llm_gateway.config.models import GuardrailPipelineConfig, GuardrailFailMode
from llm_gateway.errors.models import GatewayException
from llm_gateway.errors.codes import GatewayErrorCode
from llm_gateway.middleware.guardrails.base import Guardrail, GuardrailAction, GuardrailContext

logger = logging.getLogger(__name__)

class StreamingGuardrailPipeline:
    def __init__(
        self, 
        guardrails: Sequence[Guardrail], 
        config: GuardrailPipelineConfig,
        streaming_max_buffer_chars: int = 10000,
        streaming_inspection_interval_chars: int = 500
    ):
        self.guardrails = guardrails
        self.config = config
        self.streaming_max_buffer_chars = streaming_max_buffer_chars
        self.streaming_inspection_interval_chars = streaming_inspection_interval_chars

    async def wrap_stream(
        self, stream: AsyncIterator[str], context: GuardrailContext
    ) -> AsyncIterator[str]:
        if not self.guardrails:
            async for chunk in stream:
                yield chunk
            return

        buffer: List[str] = []
        buffer_len = 0
        inspected_len = 0
        critical_violation_flag = asyncio.Event()
        violation_reason = ""
        background_tasks: set[asyncio.Task] = set()

        async def _check_buffer(content: str):
            nonlocal violation_reason
            for guardrail in self.guardrails:
                try:
                    result = await guardrail.check(content, context)
                    if result.action == GuardrailAction.BLOCK:
                        violation_reason = result.reason or "Blocked by streaming guardrail"
                        critical_violation_flag.set()
                        break
                except Exception as e:
                    logger.error(f"Error in streaming guardrail {guardrail.name}: {e}")
                    if getattr(self.config, 'fail_mode', None) == GuardrailFailMode.FAIL_CLOSED:
                        violation_reason = "Internal error in guardrail pipeline (fail closed)"
                        critical_violation_flag.set()
                        break

        try:
            async for chunk in stream:
                if critical_violation_flag.is_set():
                    raise GatewayException(
                        code=GatewayErrorCode.GUARDRAIL_VIOLATION,
                        message=f"Stream blocked by guardrail: {violation_reason}"
                    )
                
                yield chunk
                
                buffer.append(chunk)
                chunk_len = len(chunk)
                buffer_len += chunk_len
                
                if buffer_len - inspected_len >= self.streaming_inspection_interval_chars:
                    content_to_check = "".join(buffer)
                    task = asyncio.create_task(_check_buffer(content_to_check))
                    background_tasks.add(task)
                    task.add_done_callback(background_tasks.discard)
                    inspected_len = buffer_len

                # Trim buffer to bounded memory
                if buffer_len > self.streaming_max_buffer_chars:
                    excess = buffer_len - self.streaming_max_buffer_chars
                    current_str = "".join(buffer)
                    buffer = [current_str[excess:]]
                    buffer_len = self.streaming_max_buffer_chars
                    inspected_len = min(inspected_len, buffer_len)
                    
        finally:
            for task in background_tasks:
                task.cancel()
