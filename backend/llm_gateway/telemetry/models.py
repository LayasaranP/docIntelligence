from __future__ import annotations

from datetime import datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field

class TelemetryEvent(BaseModel):
    """Pydantic model capturing all gateway metrics."""
    request_id: str
    tenant_id: Optional[str] = None
    api_key_hash: Optional[str] = None
    provider: str
    model: str
    model_version: Optional[str] = None
    
    input_tokens: int = 0
    output_tokens: int = 0
    cached_tokens: int = 0
    total_tokens: int = 0
    
    cost_usd: float = 0.0
    latency_ms: float = 0.0
    ttft_ms: Optional[float] = None
    itl_ms: Optional[float] = None
    
    retry_count: int = 0
    fallback_path: Optional[str] = None
    cache_hit: bool = False
    
    guardrail_outcomes: List[Dict[str, Any]] = Field(default_factory=list)
    error_category: Optional[str] = None
    circuit_state: Optional[str] = None
    
    timestamp: datetime = Field(default_factory=datetime.utcnow)
