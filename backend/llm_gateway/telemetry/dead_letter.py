from __future__ import annotations

import json
import logging
from typing import List, Optional
from datetime import datetime
from pathlib import Path

from llm_gateway.telemetry.models import TelemetryEvent

logger = logging.getLogger(__name__)

class DeadLetterHandler:
    """Handles failed telemetry events by logging to file or Redis."""
    
    def __init__(self, file_path: Optional[str] = None, redis_client=None, list_name: str = "telemetry_dlq"):
        self.file_path = Path(file_path) if file_path else None
        self.redis = redis_client
        self.list_name = list_name

    async def store(self, events: List[TelemetryEvent], error: str) -> None:
        """Stores failed events."""
        if not events:
            return
            
        data = {
            "timestamp": datetime.utcnow().isoformat(),
            "error": error,
            "events": [e.model_dump(mode='json') for e in events]
        }
        
        if self.file_path:
            try:
                self.file_path.parent.mkdir(parents=True, exist_ok=True)
                with open(self.file_path, "a") as f:
                    f.write(json.dumps(data) + "\n")
            except Exception as e:
                logger.error(f"Failed to write to dead letter file: {e}")
                
        if self.redis:
            try:
                payloads = [json.dumps(d) for d in data["events"]]
                # Note: assuming upstash_redis async interface
                await self.redis.rpush(self.list_name, *payloads)
            except Exception as e:
                logger.error(f"Failed to write to dead letter Redis list: {e}")
