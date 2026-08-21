from __future__ import annotations

from typing import List
import json

from llm_gateway.telemetry.models import TelemetryEvent
from llm_gateway.telemetry.sinks.base import TelemetrySink

class QStashSink(TelemetrySink):
    """Publishes telemetry events using Upstash QStash."""
    
    def __init__(self, token: str, topic_url: str):
        from qstash import AsyncQStash
        self.client = AsyncQStash(token)
        self.topic_url = topic_url

    async def publish(self, events: List[TelemetryEvent]) -> None:
        if not events:
            return
        
        # Batch publish if supported, or loop
        for event in events:
            payload = event.model_dump(mode='json')
            await self.client.publish_json({
                "url": self.topic_url,
                "body": payload
            })
