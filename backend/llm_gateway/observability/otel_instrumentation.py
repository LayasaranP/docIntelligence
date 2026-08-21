from __future__ import annotations

import logging
from typing import Dict, Any, Optional
import contextlib

logger = logging.getLogger(__name__)

class DummySpan:
    def set_attribute(self, key: str, value: Any) -> None:
        pass
    
    def set_status(self, status: Any) -> None:
        pass
        
    def end(self) -> None:
        pass

class OTelInstrumentation:
    """Lightweight OpenTelemetry wrapper."""
    
    def __init__(self):
        self._tracer = None
        try:
            from opentelemetry import trace
            self._tracer = trace.get_tracer("llm_gateway")
        except ImportError:
            logger.warning("opentelemetry not installed. OTel disabled.")

    @contextlib.contextmanager
    def start_span(self, name: str, attributes: Optional[Dict[str, Any]] = None):
        """Context manager to start and end a span."""
        if not self._tracer:
            yield DummySpan()
            return
            
        with self._tracer.start_as_current_span(name, attributes=attributes or {}) as span:
            yield span

    def end_span(self, span: Any, status: Any, attributes: Optional[Dict[str, Any]] = None) -> None:
        """Manually ends a span with status and attributes."""
        if isinstance(span, DummySpan):
            return
        if attributes:
            for k, v in attributes.items():
                span.set_attribute(k, v)
        if status:
            span.set_status(status)
        span.end()
