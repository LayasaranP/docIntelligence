from __future__ import annotations

import asyncio
import logging
import time
from collections import deque
from enum import Enum
from typing import Any, Dict, Optional, Tuple

from llm_gateway.config.models import CircuitBreakerConfig
from llm_gateway.errors.codes import GatewayErrorCode
from llm_gateway.errors.models import GatewayException, ProblemDetail

logger = logging.getLogger(__name__)


class CircuitState(str, Enum):
    CLOSED = "CLOSED"
    OPEN = "OPEN"
    HALF_OPEN = "HALF_OPEN"


class CircuitBreaker:
    """Per-endpoint circuit breaker."""

    def __init__(self, endpoint_key: str, config: CircuitBreakerConfig, redis_client: Any = None):
        self.endpoint_key = endpoint_key
        self.config = config
        self.redis_client = redis_client

        raw_thresh = getattr(config, "failure_threshold_pct", 50.0)
        self._threshold_pct = raw_thresh / 100.0 if raw_thresh > 1.0 else raw_thresh
        self._min_samples = getattr(config, "min_samples", 5)
        self._window_size = getattr(config, "rolling_window_seconds", 30.0)
        self._reset_timeout_seconds = getattr(config, "reset_timeout_seconds", 30.0)
        self._consecutive_429_threshold = getattr(config, "consecutive_429_threshold", 10)

        self._state = CircuitState.CLOSED
        self._failures: deque[Tuple[float, bool]] = deque()
        self._opened_at: Optional[float] = None
        self._consecutive_429_count = 0

        self._lock = asyncio.Lock()
        self._half_open_lock = asyncio.Lock()

    @property
    def state(self) -> CircuitState:
        now = time.time()
        if self._state == CircuitState.OPEN:
            if self._opened_at and now - self._opened_at >= self._reset_timeout_seconds:
                return CircuitState.HALF_OPEN
        return self._state

    def _cleanup_window(self, now: float) -> None:
        cutoff = now - self._window_size
        while self._failures and self._failures[0][0] < cutoff:
            self._failures.popleft()

    async def allow_request(self) -> bool:
        """Checks if a request is allowed to pass through."""
        async with self._lock:
            now = time.time()
            if self._state == CircuitState.OPEN:
                if self._opened_at and now - self._opened_at >= self._reset_timeout_seconds:
                    self._state = CircuitState.HALF_OPEN
                else:
                    raise GatewayException(
                        ProblemDetail(
                            type=GatewayErrorCode.CIRCUIT_OPEN.problem_type_uri,
                            title="Circuit Breaker Open",
                            status=503,
                            detail=f"Circuit OPEN for endpoint {self.endpoint_key}",
                            code=GatewayErrorCode.CIRCUIT_OPEN.value,
                            retryable=True,
                        )
                    )

            if self._state == CircuitState.HALF_OPEN:
                if self._half_open_lock.locked():
                    raise GatewayException(
                        ProblemDetail(
                            type=GatewayErrorCode.CIRCUIT_OPEN.problem_type_uri,
                            title="Circuit Breaker Half-Open",
                            status=503,
                            detail=f"Circuit HALF_OPEN for endpoint {self.endpoint_key}, probe in progress",
                            code=GatewayErrorCode.CIRCUIT_OPEN.value,
                            retryable=True,
                        )
                    )
                await self._half_open_lock.acquire()
                return True

            return True

    def _is_failure(self, status_code: Optional[int], exc: Optional[Exception]) -> bool:
        if exc is not None:
            return True
        if status_code is not None:
            if status_code >= 500:
                return True
        return False

    async def record_success(self) -> None:
        async with self._lock:
            if self._state == CircuitState.HALF_OPEN:
                self._state = CircuitState.CLOSED
                self._opened_at = None
                self._failures.clear()
                self._consecutive_429_count = 0
                if self._half_open_lock.locked():
                    self._half_open_lock.release()
            elif self._state == CircuitState.CLOSED:
                self._consecutive_429_count = 0
                self._failures.append((time.time(), False))
                self._cleanup_window(time.time())

    async def record_failure(self, status_code: Optional[int] = None, exc: Optional[Exception] = None) -> None:
        async with self._lock:
            now = time.time()
            is_fail = self._is_failure(status_code, exc)

            if status_code == 429:
                self._consecutive_429_count += 1
                if self._consecutive_429_count >= self._consecutive_429_threshold:
                    self._state = CircuitState.OPEN
                    self._opened_at = now
                    return
            else:
                self._consecutive_429_count = 0

            if self._state == CircuitState.HALF_OPEN:
                if is_fail:
                    self._state = CircuitState.OPEN
                    self._opened_at = now
                if self._half_open_lock.locked():
                    self._half_open_lock.release()
            elif self._state == CircuitState.CLOSED:
                self._failures.append((now, is_fail))
                self._cleanup_window(now)

                if len(self._failures) >= self._min_samples:
                    fail_count = sum(1 for _, failed in self._failures if failed)
                    if fail_count / len(self._failures) >= self._threshold_pct:
                        self._state = CircuitState.OPEN
                        self._opened_at = now


class CircuitBreakerRegistry:
    """Manages multiple CircuitBreaker instances by endpoint key."""

    def __init__(self, config: CircuitBreakerConfig, redis_client: Any = None):
        self.config = config
        self.redis_client = redis_client
        self._breakers: Dict[str, CircuitBreaker] = {}
        self._lock = asyncio.Lock()

    def get(self, endpoint_key: str) -> Optional[CircuitBreaker]:
        return self._breakers.get(endpoint_key)

    def get_or_create(self, endpoint_key: str) -> CircuitBreaker:
        if endpoint_key not in self._breakers:
            self._breakers[endpoint_key] = CircuitBreaker(
                endpoint_key=endpoint_key,
                config=self.config,
                redis_client=self.redis_client,
            )
        return self._breakers[endpoint_key]

    async def get_breaker(self, endpoint_key: str) -> CircuitBreaker:
        async with self._lock:
            return self.get_or_create(endpoint_key)
