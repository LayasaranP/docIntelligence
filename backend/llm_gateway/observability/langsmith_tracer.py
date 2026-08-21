from __future__ import annotations

import logging
import random
from typing import Optional, Dict, Any

from llm_gateway.config.models import LangSmithConfig
from llm_gateway.middleware.base import GatewayRequest
from llm_gateway.observability.privacy_filter import PrivacyFilter

logger = logging.getLogger(__name__)

class LangSmithTracer:
    """Integrates with LangSmith for tracing Gateway requests."""
    
    def __init__(self, config: LangSmithConfig):
        self.config = config
        self._client = None
    
    @property
    def client(self):
        if self._client is None and self.config.enabled:
            try:
                from langsmith import Client
                self._client = Client(api_key=self.config.api_key)
            except ImportError:
                logger.warning("LangSmith SDK not installed. Tracing disabled.")
            except Exception as e:
                logger.error(f"Failed to initialize LangSmith client: {e}")
        return self._client

    def start_trace(self, request: GatewayRequest) -> Optional[Any]:
        """Creates a parent run."""
        if not self.config.enabled or not self.client:
            return None
            
        if random.random() > self.config.sampling_rate:
            return None
            
        try:
            from langsmith import RunTree
            
            inputs = {"messages": request.messages}
            if self.config.redact_pii_in_traces:
                inputs = PrivacyFilter.filter_metadata(inputs)
                
            run = RunTree(
                name=f"Gateway-{request.provider}-{request.model}",
                run_type="chain",
                inputs=inputs,
                client=self.client,
                extra={
                    "metadata": {
                        "request_id": request.id,
                        "provider": request.provider,
                        "model": request.model
                    }
                }
            )
            run.post()
            return run
        except Exception as e:
            logger.error(f"Failed to start LangSmith trace: {e}")
            return None

    def start_child(self, parent: Any, name: str, run_type: str, inputs: Dict[str, Any]) -> Optional[Any]:
        if parent is None:
            return None
        try:
            filtered_inputs = PrivacyFilter.filter_metadata(inputs) if self.config.redact_pii_in_traces else inputs
            child = parent.create_child(
                name=name,
                run_type=run_type,
                inputs=filtered_inputs
            )
            child.post()
            return child
        except Exception as e:
            logger.error(f"Failed to start LangSmith child trace: {e}")
            return None

    def end_trace(self, run: Any, outputs: Dict[str, Any], error: Optional[str] = None) -> None:
        if run is None:
            return
        try:
            if error:
                run.end(error=error)
            else:
                filtered_outputs = PrivacyFilter.filter_metadata(outputs) if self.config.redact_pii_in_traces else outputs
                run.end(outputs=filtered_outputs)
            run.patch()
        except Exception as e:
            logger.error(f"Failed to end LangSmith trace: {e}")
