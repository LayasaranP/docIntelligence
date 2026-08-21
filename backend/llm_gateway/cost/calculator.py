from __future__ import annotations

from typing import Optional, Union
from pydantic import BaseModel

from llm_gateway.cost.pricing_matrix import PricingMatrix


class RequestCost(BaseModel):
    input_cost: float = 0.0
    output_cost: float = 0.0
    cached_cost: float = 0.0
    total_cost: float = 0.0
    currency: str = "USD"
    pricing_version: Optional[Union[int, str]] = None


class CostCalculator:
    """Calculates cost of a request based on pricing matrix."""

    def __init__(self, matrix: PricingMatrix):
        self.matrix = matrix

    def calculate(
        self,
        provider: str,
        model: str,
        input_tokens: int,
        output_tokens: int,
        cached_tokens: int = 0,
    ) -> RequestCost:
        """Calculates cost for given token counts."""
        entry = self.matrix.get_price(provider, model)
        if not entry:
            return RequestCost()

        # Active input tokens = max(0, input_tokens - cached_tokens)
        active_input_tokens = max(0, input_tokens - cached_tokens)

        input_cost = (active_input_tokens / 1_000_000) * entry.input_price_per_1m
        cached_cost = (cached_tokens / 1_000_000) * entry.cached_input_price_per_1m
        output_cost = (output_tokens / 1_000_000) * entry.output_price_per_1m

        total_cost = input_cost + cached_cost + output_cost

        return RequestCost(
            input_cost=input_cost,
            output_cost=output_cost,
            cached_cost=cached_cost,
            total_cost=total_cost,
            currency=entry.currency,
            pricing_version=entry.version,
        )
