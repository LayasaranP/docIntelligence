from __future__ import annotations

import asyncio
import logging
import random
from typing import List, Protocol, Optional, Any

from llm_gateway.config.models import OverloadPolicy
from llm_gateway.telemetry.models import TelemetryEvent
from llm_gateway.telemetry.sinks.base import TelemetrySink
from llm_gateway.telemetry.dead_letter import DeadLetterHandler

logger = logging.getLogger(__name__)


class TelemetryProducer:
    """Async buffered event pipeline for telemetry."""

    def __init__(
        self,
        sink: TelemetrySink,
        policy: Any = None,
        dead_letter: Any = None,
        flush_interval_seconds: float = 5.0,
        batch_size: int = 100,
        sampling_rate: float = 1.0,
    ):
        self.sink = sink
        self.policy = policy
        self.dead_letter = dead_letter or DeadLetterHandler()

        flush_val = getattr(policy, "flush_interval_seconds", None)
        self.flush_interval_seconds = flush_val if isinstance(flush_val, (int, float)) else flush_interval_seconds

        batch_val = getattr(policy, "batch_size", None)
        self.batch_size = batch_val if isinstance(batch_val, int) else batch_size

        samp_val = getattr(policy, "sampling_rate", None)
        self.sampling_rate = samp_val if isinstance(samp_val, (int, float)) else sampling_rate

        max_queue_val = getattr(policy, "max_queue_size", None)
        max_queue = max_queue_val if isinstance(max_queue_val, int) else 10000
        self._queue: asyncio.Queue[TelemetryEvent] = asyncio.Queue(maxsize=max_queue)
        self._task: Optional[asyncio.Task] = None
        self._stop_event = asyncio.Event()

    async def start(self) -> None:
        """Starts the background flush loop."""
        self._stop_event.clear()
        self._task = asyncio.create_task(self._flush_loop())

    async def shutdown(self) -> None:
        """Stops the background loop and flushes remaining events."""
        self._stop_event.set()
        if self._task:
            await self._task
        while not self._queue.empty():
            await self._flush_batch()

    async def emit(self, event: TelemetryEvent) -> None:
        """Enqueues an event without blocking."""
        if random.random() > self.sampling_rate:
            return

        try:
            self._queue.put_nowait(event)
        except asyncio.QueueFull:
            drop_when_full = getattr(self.policy, "drop_when_full", True) if self.policy else True
            if drop_when_full:
                logger.warning("Telemetry queue full, dropping event")
            else:
                try:
                    await asyncio.wait_for(self._queue.put(event), timeout=0.1)
                except asyncio.TimeoutError:
                    logger.warning("Telemetry queue full (timeout), dropping event")

    async def _flush_loop(self) -> None:
        """Background loop to periodically flush batches."""
        while not self._stop_event.is_set():
            try:
                await asyncio.wait_for(self._stop_event.wait(), timeout=self.flush_interval_seconds)
            except asyncio.TimeoutError:
                pass

            await self._flush_batch()

    async def _flush_batch(self) -> None:
        """Flushes up to batch_size events."""
        batch: List[TelemetryEvent] = []
        while not self._queue.empty() and len(batch) < self.batch_size:
            batch.append(self._queue.get_nowait())

        if not batch:
            return

        retries = 0
        max_retries = 3
        while retries <= max_retries:
            try:
                await self.sink.publish(batch)
                return
            except Exception as e:
                retries += 1
                if retries > max_retries:
                    logger.error(f"Failed to publish telemetry after {max_retries} retries: {e}")
                    await self.dead_letter.store(batch, str(e))
                else:
                    backoff = (2 ** retries) + random.uniform(0, 1)
                    await asyncio.sleep(min(backoff, 0.05))
