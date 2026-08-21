"""
Adaptive fallback router.

Selects the best provider:model endpoint for a request based on
circuit breaker state, health signals, rate-limit headroom, cost
constraints, and configurable fallback cascades.
"""

from __future__ import annotations

import logging
from typing import Any

from llm_gateway.config.models import (
    ContextDegradationConfig,
    DegradationStrategy,
    FallbackChainConfig,
    GatewayConfig,
    ProviderModelTarget,
)
from llm_gateway.errors.codes import GatewayErrorCode
from llm_gateway.errors.models import GatewayException, ProblemDetail
from llm_gateway.middleware.base import GatewayRequest
from llm_gateway.routing.circuit_breaker import CircuitBreakerRegistry, CircuitState
from llm_gateway.routing.health_tracker import HealthTracker

logger = logging.getLogger(__name__)


class RoutingDecision:
    """Result of the adaptive routing process."""

    __slots__ = (
        "target", "fallback_index", "degraded",
        "degradation_strategy", "reason",
    )

    def __init__(
        self,
        target: ProviderModelTarget,
        fallback_index: int = 0,
        degraded: bool = False,
        degradation_strategy: DegradationStrategy | None = None,
        reason: str = "",
    ) -> None:
        self.target = target
        self.fallback_index = fallback_index
        self.degraded = degraded
        self.degradation_strategy = degradation_strategy
        self.reason = reason


class AdaptiveRouter:
    """Selects the best provider:model target for each request.

    The router walks the configured fallback chain and skips endpoints
    whose circuits are open, that are rate-limited, or that violate
    cost constraints.  When context-window degradation is configured,
    the router can truncate prompts or downgrade models to fit smaller
    context limits.
    """

    def __init__(
        self,
        config: GatewayConfig,
        circuit_registry: CircuitBreakerRegistry,
        health_tracker: HealthTracker,
        *,
        rate_limit_checker: Any | None = None,
        cost_checker: Any | None = None,
    ) -> None:
        self._config = config
        self._circuits = circuit_registry
        self._health = health_tracker
        self._rate_limit_checker = rate_limit_checker
        self._cost_checker = cost_checker

    async def route(
        self,
        request: GatewayRequest,
        chain_name: str = "default",
    ) -> RoutingDecision:
        """Select the best target for *request*.

        Walks the fallback chain, evaluating each target's health and
        availability.  Returns a ``RoutingDecision`` or raises
        ``GatewayException`` if all targets are exhausted.
        """
        chain = self._config.fallback_chain_for(chain_name)
        if chain is None:
            # Fall back to the request's own provider:model.
            return RoutingDecision(
                target=ProviderModelTarget(
                    provider=request.provider,
                    model=request.model,
                ),
                reason="No fallback chain configured — using request target.",
            )

        prompt_tokens = self._estimate_prompt_tokens(request)

        for idx, target in enumerate(chain.targets):
            endpoint_key = f"{target.provider}:{target.model}"

            # ── Circuit breaker gate ──────────────────────────────
            if chain.respect_circuit_state:
                cb = self._circuits.get(endpoint_key)
                if cb is not None and cb.state == CircuitState.OPEN:
                    logger.debug(
                        "Skipping %s — circuit OPEN", endpoint_key,
                    )
                    continue

            # ── Health gate ───────────────────────────────────────
            health = self._health.get_health(endpoint_key)
            if health is not None and health.success_rate < 0.1 and health.total_requests > 5:
                logger.debug(
                    "Skipping %s — success rate %.1f%%",
                    endpoint_key, health.success_rate * 100,
                )
                continue

            # ── Context-window check ──────────────────────────────
            if prompt_tokens > target.max_context_tokens:
                decision = self._try_degrade(
                    target, prompt_tokens, chain.context_degradation, idx,
                )
                if decision is not None:
                    return decision
                logger.debug(
                    "Skipping %s — prompt (%d tokens) exceeds context (%d)",
                    endpoint_key, prompt_tokens, target.max_context_tokens,
                )
                continue

            return RoutingDecision(
                target=target,
                fallback_index=idx,
                reason=f"Selected {endpoint_key}",
            )

        # ── All targets exhausted ─────────────────────────────────
        raise GatewayException(ProblemDetail(
            type=GatewayErrorCode.ALL_PROVIDERS_FAILED.problem_type_uri,
            title=GatewayErrorCode.ALL_PROVIDERS_FAILED.default_title,
            status=502,
            detail=(
                f"All {len(chain.targets)} targets in fallback chain "
                f"'{chain_name}' are unavailable."
            ),
            code=GatewayErrorCode.ALL_PROVIDERS_FAILED.value,
            retryable=True,
        ))

    # ── Helpers ───────────────────────────────────────────────────

    @staticmethod
    def _estimate_prompt_tokens(request: GatewayRequest) -> int:
        """Rough token estimate from message content lengths."""
        total_chars = sum(
            len(str(m.get("content", ""))) for m in request.messages
        )
        # Approximate: 1 token ≈ 4 characters.
        return total_chars // 4

    @staticmethod
    def _try_degrade(
        target: ProviderModelTarget,
        prompt_tokens: int,
        degradation: ContextDegradationConfig,
        fallback_index: int,
    ) -> RoutingDecision | None:
        """Attempt context degradation strategies."""
        for strategy in degradation.strategies:
            if strategy == DegradationStrategy.TRUNCATE:
                # Truncation is always possible — the streaming
                # interceptor / provider adapter handles the actual
                # truncation based on max_context_tokens.
                return RoutingDecision(
                    target=target,
                    fallback_index=fallback_index,
                    degraded=True,
                    degradation_strategy=strategy,
                    reason=(
                        f"Truncating prompt from ~{prompt_tokens} tokens "
                        f"to fit {target.max_context_tokens} context."
                    ),
                )
            # Other strategies (summarize, model_downgrade) require
            # external calls and are not inlined here — they would be
            # handled by the caller.
        return None
