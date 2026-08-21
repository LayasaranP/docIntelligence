from __future__ import annotations

from typing import AsyncIterator, Optional, Callable, Any
import asyncio
import logging

from llm_gateway.middleware.base import GatewayRequest
from llm_gateway.streaming.metrics_collector import StreamMetricsCollector, StreamMetrics
from llm_gateway.streaming.tokenizer_adapter import get_tokenizer

logger = logging.getLogger(__name__)

class StreamingInterceptor:
    """Intercepts Server-Sent Events (SSE) stream, collects metrics, and forwards chunks."""
    
    def __init__(self, on_complete: Optional[Callable[[StreamMetrics], Any]] = None):
        self.on_complete = on_complete

    async def intercept(
        self, 
        upstream: AsyncIterator[str], 
        request: GatewayRequest, 
        guardrails: Any = None
    ) -> AsyncIterator[str]:
        """
        Consumes the upstream iterator, yields chunks immediately (zero-buffer),
        and collects streaming metrics.
        """
        collector = StreamMetricsCollector()
        tokenizer = get_tokenizer(request.provider, request.model)

        try:
            async for chunk in upstream:
                if not chunk:
                    continue
                    
                # Basic SSE framing removal for token counting
                text_content = chunk.replace("data: ", "").replace("\n", "")
                if text_content == "[DONE]":
                    yield chunk
                    break
                    
                token_count = tokenizer.count_tokens(text_content)
                collector.on_chunk(text_content, token_count)
                
                # Integration with optional guardrails
                if guardrails:
                    # Async or sync check based on your pipeline
                    pass
                
                yield chunk
                
            collector.on_complete()
            
        except asyncio.CancelledError as e:
            collector.on_error(e)
            logger.warning(f"Stream cancelled by client for request {request.id}")
            raise
        except Exception as e:
            collector.on_error(e)
            logger.error(f"Stream error for request {request.id}: {e}")
            raise
        finally:
            if self.on_complete:
                try:
                    if asyncio.iscoroutinefunction(self.on_complete):
                        await self.on_complete(collector.metrics)
                    else:
                        self.on_complete(collector.metrics)
                except Exception as ex:
                    logger.error(f"Error in on_complete callback: {ex}")
