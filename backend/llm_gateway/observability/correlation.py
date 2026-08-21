from __future__ import annotations

import uuid
from typing import Dict

def generate_request_id() -> str:
    """Generates a UUID v4 hex string for request correlation."""
    return uuid.uuid4().hex

def get_correlation_headers(request_id: str) -> Dict[str, str]:
    """Returns headers used for tracing and correlation."""
    return {
        "X-Request-ID": request_id,
        "X-Correlation-ID": request_id
    }
