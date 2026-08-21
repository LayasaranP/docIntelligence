from __future__ import annotations

from typing import Protocol, List

from llm_gateway.telemetry.models import TelemetryEvent

class TelemetrySink(Protocol):
    """Protocol for telemetry sinks."""
    
    async def publish(self, events: List[TelemetryEvent]) -> None:
        """Publishes a batch of events."""
        ...
