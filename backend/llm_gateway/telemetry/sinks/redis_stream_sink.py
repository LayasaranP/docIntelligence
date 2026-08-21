from __future__ import annotations

from typing import List

from llm_gateway.telemetry.models import TelemetryEvent
from llm_gateway.telemetry.sinks.base import TelemetrySink

class RedisStreamSink(TelemetrySink):
    """Publishes telemetry events to a Redis Stream."""
    
    def __init__(self, redis_client, stream_name: str, maxlen: int = 10000):
        self.redis = redis_client
        self.stream_name = stream_name
        self.maxlen = maxlen

    async def publish(self, events: List[TelemetryEvent]) -> None:
        if not events:
            return
            
        pipeline = self.redis.pipeline()
        for event in events:
            # Flatten dict for Redis HASH format in streams
            payload = {k: str(v) for k, v in event.model_dump(mode='json').items()}
            # Note: assuming upstash_redis async pipeline syntax
            pipeline.xadd(
                self.stream_name, 
                fields=payload,
                maxlen=self.maxlen,
                approximate=True
            )
        await pipeline.exec()
