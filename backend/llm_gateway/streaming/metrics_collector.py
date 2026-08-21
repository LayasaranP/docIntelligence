from __future__ import annotations

import time
from typing import Optional

from pydantic import BaseModel


class StreamMetrics(BaseModel):
    """Metrics collected during a streaming response."""
    ttft_ms: Optional[float] = None
    itl_ms: Optional[float] = None
    total_duration_ms: Optional[float] = None
    token_count: int = 0
    chunk_count: int = 0
    bytes_streamed: int = 0
    error: Optional[str] = None


class StreamMetricsCollector:
    """Non-blocking collector for streaming response metrics."""

    def __init__(self):
        self._start_time: float = time.perf_counter()
        self._first_chunk_time: Optional[float] = None
        self._last_chunk_time: Optional[float] = None
        
        self._chunk_count: int = 0
        self._bytes_streamed: int = 0
        self._token_count: int = 0
        
        self._sum_itl_ms: float = 0.0
        self._itl_count: int = 0
        
        self._error: Optional[str] = None
        self._end_time: Optional[float] = None

    def on_first_chunk(self) -> None:
        """Called when the first chunk is received."""
        if self._first_chunk_time is None:
            now = time.perf_counter()
            self._first_chunk_time = now
            self._last_chunk_time = now

    def on_chunk(self, text: str, token_count: int = 0) -> None:
        """Called for each chunk received."""
        now = time.perf_counter()
        
        if self._chunk_count == 0:
            self.on_first_chunk()
        elif self._last_chunk_time is not None:
            interval_ms = (now - self._last_chunk_time) * 1000
            self._sum_itl_ms += interval_ms
            self._itl_count += 1
            
        self._last_chunk_time = now
        self._chunk_count += 1
        self._bytes_streamed += len(text.encode('utf-8'))
        self._token_count += token_count

    def on_complete(self) -> None:
        """Called when the stream completes successfully."""
        self._end_time = time.perf_counter()

    def on_error(self, exc: Exception) -> None:
        """Called when an error occurs during streaming."""
        self._end_time = time.perf_counter()
        self._error = str(exc)

    @property
    def metrics(self) -> StreamMetrics:
        """Returns the collected metrics."""
        end = self._end_time or time.perf_counter()
        
        ttft_ms = None
        if self._first_chunk_time is not None:
            ttft_ms = (self._first_chunk_time - self._start_time) * 1000
            
        itl_ms = None
        if self._itl_count > 0:
            itl_ms = self._sum_itl_ms / self._itl_count
            
        total_duration_ms = (end - self._start_time) * 1000

        return StreamMetrics(
            ttft_ms=ttft_ms,
            itl_ms=itl_ms,
            total_duration_ms=total_duration_ms,
            token_count=self._token_count,
            chunk_count=self._chunk_count,
            bytes_streamed=self._bytes_streamed,
            error=self._error
        )
