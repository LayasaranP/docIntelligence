from __future__ import annotations

import sys
from typing import List

from llm_gateway.telemetry.models import TelemetryEvent
from llm_gateway.telemetry.sinks.base import TelemetrySink

class ConsoleSink(TelemetrySink):
    """Prints telemetry events to stdout for debugging."""
    
    async def publish(self, events: List[TelemetryEvent]) -> None:
        for event in events:
            print(f"[TELEMETRY] {event.model_dump_json()}", file=sys.stdout)
