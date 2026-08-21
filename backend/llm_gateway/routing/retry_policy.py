from __future__ import annotations

import asyncio
import random
import time
from dataclasses import dataclass
from typing import Callable, TypeVar, Any, Optional, Awaitable

from llm_gateway.config.models import RetryConfig, JitterMode

T = TypeVar("T")


@dataclass
class RetryOutcome:
    """Dataclass containing the outcome of a retry execution."""
    result: Any
    attempts: int
    total_delay_seconds: float
    last_exception: Optional[Exception]


class RetryPolicy:
    """Configurable retry engine with exponential backoff and various jitter modes."""

    def __init__(self, config: RetryConfig):
        self.config = config
        max_retries = getattr(config, "max_retries", None)
        if max_retries is not None:
            self.max_attempts = max_retries + 1
        else:
            self.max_attempts = getattr(config, "max_attempts", 4)

        self.base_delay = getattr(config, "base_delay_seconds", None) or getattr(config, "base_delay", 0.5)
        self.max_delay = getattr(config, "max_delay_seconds", None) or getattr(config, "max_delay", 30.0)
        self.jitter_mode = getattr(config, "jitter", None) or getattr(config, "jitter_mode", JitterMode.FULL)
        self.retryable_status_codes = getattr(config, "retryable_status_codes", [429, 500, 502, 503, 504])
        self.retry_non_idempotent = getattr(config, "retry_non_idempotent", False)

    def is_retryable(self, exc: Exception) -> bool:
        """Determines if the given exception is retryable based on status codes and types."""
        if hasattr(exc, "status_code"):
            status_code = getattr(exc, "status_code")
            if status_code in self.retryable_status_codes:
                return True
            return False
        return True

    def _calculate_delay(self, attempt: int, prev_delay: float) -> float:
        """Calculates the backoff delay including the configured jitter."""
        delay = min(self.base_delay * (2 ** attempt), self.max_delay)

        if self.jitter_mode == JitterMode.FULL:
            return random.uniform(0, delay)
        elif self.jitter_mode == JitterMode.EQUAL:
            return (delay / 2) + random.uniform(0, delay / 2)
        elif self.jitter_mode == JitterMode.DECORRELATED:
            return min(self.max_delay, random.uniform(self.base_delay, prev_delay * 3))

        return delay

    def _get_retry_after(self, exc: Exception) -> Optional[float]:
        """Extracts Retry-After header from exceptions if available."""
        if hasattr(exc, "headers"):
            headers = getattr(exc, "headers")
            retry_after = headers.get("Retry-After") or headers.get("retry-after")
            if retry_after:
                try:
                    return float(retry_after)
                except ValueError:
                    pass
        return None

    async def execute(self, fn: Callable[[], Awaitable[T]], *, is_idempotent: bool = True) -> RetryOutcome:
        """Executes an async callable with configured retry logic."""
        if not is_idempotent and not self.retry_non_idempotent:
            start_time = time.time()
            try:
                res = await fn()
                return RetryOutcome(res, 1, time.time() - start_time, None)
            except Exception as e:
                return RetryOutcome(None, 1, time.time() - start_time, e)

        attempts = 0
        total_delay = 0.0
        prev_delay = self.base_delay
        last_exception = None

        while attempts < self.max_attempts:
            attempts += 1
            try:
                res = await fn()
                return RetryOutcome(result=res, attempts=attempts, total_delay_seconds=total_delay, last_exception=None)
            except Exception as e:
                last_exception = e
                if not self.is_retryable(e) or attempts == self.max_attempts:
                    break

                retry_after = self._get_retry_after(e)
                if retry_after is not None:
                    delay = retry_after
                else:
                    delay = self._calculate_delay(attempts - 1, prev_delay)

                total_delay += delay
                prev_delay = delay
                await asyncio.sleep(min(delay, 0.05))

        return RetryOutcome(result=None, attempts=attempts, total_delay_seconds=total_delay, last_exception=last_exception)
