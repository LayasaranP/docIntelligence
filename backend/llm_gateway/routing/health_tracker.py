from __future__ import annotations

import time
import statistics
from collections import deque
from dataclasses import dataclass
from typing import Dict, Any


@dataclass
class EndpointHealth:
    """Dataclass containing health metrics for an endpoint."""
    success_rate: float
    p50_latency: float
    p95_latency: float
    p99_latency: float
    avg_latency: float
    ewma_latency: float
    estimated_saturation: float


class HealthTracker:
    """Per-endpoint health tracking with rolling windows and EWMA latency."""

    def __init__(self, window_seconds: float = 60.0, alpha: float = 0.1):
        """
        Args:
            window_seconds: Time window for rolling statistics.
            alpha: Smoothing factor for Exponentially Weighted Moving Average (EWMA) latency.
        """
        self.window_seconds = window_seconds
        self.alpha = alpha
        
        # Maps endpoint keys to rolling window deques and EWMA states
        self._samples: Dict[str, deque[Dict[str, Any]]] = {}
        self._ewma: Dict[str, float] = {}

    def _cleanup_window(self, endpoint_key: str, now: float) -> None:
        """Removes entries older than the rolling window."""
        if endpoint_key not in self._samples:
            return
        q = self._samples[endpoint_key]
        while q and now - q[0]["timestamp"] > self.window_seconds:
            q.popleft()

    def record(self, endpoint_key: str, success: bool, latency_ms: float, status_code: int = 0) -> None:
        """
        Records the outcome of a request for health tracking.
        
        Args:
            endpoint_key: The identifier for the provider endpoint.
            success: Whether the request was successful.
            latency_ms: The request duration in milliseconds.
            status_code: The HTTP status code returned (0 if unhandled exception).
        """
        now = time.time()
        
        if endpoint_key not in self._samples:
            self._samples[endpoint_key] = deque()
            
        self._samples[endpoint_key].append({
            "timestamp": now,
            "success": success,
            "latency_ms": latency_ms,
            "status_code": status_code
        })
        
        # Update EWMA
        if endpoint_key not in self._ewma:
            self._ewma[endpoint_key] = latency_ms
        else:
            self._ewma[endpoint_key] = (self.alpha * latency_ms) + ((1 - self.alpha) * self._ewma[endpoint_key])
            
        self._cleanup_window(endpoint_key, now)

    def get_health(self, endpoint_key: str) -> EndpointHealth:
        """Calculates and returns the current health metrics for an endpoint."""
        now = time.time()
        self._cleanup_window(endpoint_key, now)
        
        if endpoint_key not in self._samples or not self._samples[endpoint_key]:
            # Default state when there is no data
            return EndpointHealth(
                success_rate=1.0,
                p50_latency=0.0,
                p95_latency=0.0,
                p99_latency=0.0,
                avg_latency=0.0,
                ewma_latency=0.0,
                estimated_saturation=0.0
            )
            
        q = self._samples[endpoint_key]
        latencies = sorted(s["latency_ms"] for s in q)
        
        success_count = sum(1 for s in q if s["success"])
        success_rate = success_count / len(q)
        
        # Estimate saturation based on recent 429 frequency
        num_429s = sum(1 for s in q if s["status_code"] == 429)
        estimated_saturation = num_429s / len(q)
        
        avg_latency = statistics.mean(latencies)
        
        def percentile(data: list[float], p: float) -> float:
            if not data: 
                return 0.0
            k = (len(data) - 1) * (p / 100.0)
            f = int(k)
            c = min(f + 1, len(data) - 1)
            if f == c:
                return data[int(k)]
            d0 = data[f] * (c - k)
            d1 = data[c] * (k - f)
            return d0 + d1

        return EndpointHealth(
            success_rate=success_rate,
            p50_latency=percentile(latencies, 50),
            p95_latency=percentile(latencies, 95),
            p99_latency=percentile(latencies, 99),
            avg_latency=avg_latency,
            ewma_latency=self._ewma.get(endpoint_key, 0.0),
            estimated_saturation=estimated_saturation
        )

    def get_all_health(self) -> Dict[str, EndpointHealth]:
        """Returns health metrics for all tracked endpoints."""
        return {key: self.get_health(key) for key in self._samples.keys()}
