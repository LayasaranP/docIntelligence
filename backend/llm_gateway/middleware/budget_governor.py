from __future__ import annotations

import logging
import time
from datetime import datetime, timezone, timedelta
from pathlib import Path
from typing import Any, Callable, Dict, Optional, Protocol

from upstash_redis.asyncio import Redis

from llm_gateway.config.models import BudgetConfig
from llm_gateway.middleware.base import (
    CallNext,
    GatewayRequest,
    GatewayResponse,
    Middleware,
)
from llm_gateway.errors.models import GatewayException, ProblemDetail
from llm_gateway.errors.codes import GatewayErrorCode

logger = logging.getLogger(__name__)


class CostCalculator(Protocol):
    """Protocol for calculating costs from token usage."""
    def calculate_cost(self, request: GatewayRequest, tokens: int) -> float:
        ...


class BudgetGovernorMiddleware:
    """Middleware for budget enforcement using Upstash Redis."""

    def __init__(
        self,
        config: BudgetConfig,
        cost_calculator: Any | None = None,
        redis: Optional[Redis] = None,
    ):
        self.config = config
        self.cost_calculator = cost_calculator
        if redis is not None:
            self.redis = redis
        else:
            try:
                self.redis = Redis.from_env()
            except Exception:
                self.redis = None

        self._budget_script_path = (
            Path(__file__).parent.parent / "scripts" / "budget_counter.lua"
        )
        self._budget_script = ""
        self._load_scripts()

    def _load_scripts(self) -> None:
        """Load Lua scripts from disk."""
        try:
            if self._budget_script_path.exists():
                self._budget_script = self._budget_script_path.read_text(
                    encoding="utf-8"
                )
        except Exception as e:
            logger.warning(f"Error loading budget Lua script: {e}")

    @property
    def name(self) -> str:
        return "budget_governor"

    @property
    def enabled(self) -> bool:
        return getattr(self.config, "enabled", True)

    async def process_request(
        self,
        request: GatewayRequest,
        call_next: CallNext,
    ) -> GatewayResponse:
        if not self.enabled:
            return await call_next(request)

        # Pre-request check
        await self._check_budget(request)

        # Proceed with request
        response = await call_next(request)
        return response

    async def _check_budget(self, request: GatewayRequest) -> None:
        """Estimate cost and check if it exceeds budget limits."""
        if not self.redis:
            return

        tenant_id = (
            getattr(request, "tenant_id", None)
            or (request.metadata.get("tenant_id") if hasattr(request, "metadata") else None)
            or "global"
        )

        max_tokens = getattr(request, "max_tokens", 1000) or 1000
        buffer_pct = getattr(self.config, "estimation_buffer_pct", 0.1)
        estimated_tokens = int(max_tokens * (1.0 + buffer_pct))

        # Calculate estimated cost
        estimated_cost = 0.0
        if self.cost_calculator:
            if hasattr(self.cost_calculator, "calculate_cost"):
                estimated_cost = self.cost_calculator.calculate_cost(request, estimated_tokens)
            elif callable(self.cost_calculator):
                estimated_cost = self.cost_calculator(request, estimated_tokens)
            elif hasattr(self.cost_calculator, "calculate"):
                calc_res = self.cost_calculator.calculate(
                    request.provider, request.model, estimated_tokens // 2, estimated_tokens // 2
                )
                estimated_cost = getattr(calc_res, "total_cost", 0.0)

        if estimated_cost <= 0:
            return

        try:
            now = datetime.now(timezone.utc)
            date_str = now.strftime("%Y%m%d")
            month_str = now.strftime("%Y%m")

            prefix = getattr(self.config, "prefix", "gw:budget")
            daily_key = f"{prefix}:{tenant_id}:daily:{date_str}"
            monthly_key = f"{prefix}:{tenant_id}:monthly:{month_str}"

            # Check daily
            daily_limit = getattr(self.config, "daily_limit_usd", None) or getattr(self.config, "daily_budget_usd", 50.0)
            if daily_limit:
                val = await self.redis.get(daily_key)
                daily_spend = float(val) if val else 0.0
                if daily_spend + estimated_cost > daily_limit:
                    raise GatewayException(
                        ProblemDetail(
                            type=GatewayErrorCode.BUDGET_EXCEEDED.problem_type_uri,
                            title="Daily Budget Exceeded",
                            status=429,
                            detail=f"Daily budget limit of ${daily_limit:.2f} exceeded for tenant {tenant_id}. Current spend: ${daily_spend:.2f}, estimated request cost: ${estimated_cost:.2f}",
                            code=GatewayErrorCode.BUDGET_EXCEEDED.value,
                            retryable=False,
                            extensions={
                                "limit": daily_limit,
                                "current_spend": daily_spend,
                                "estimated_cost": estimated_cost,
                                "period": "daily",
                            },
                        )
                    )

            # Check monthly
            monthly_limit = getattr(self.config, "monthly_limit_usd", None) or getattr(self.config, "monthly_budget_usd", 1000.0)
            if monthly_limit:
                val = await self.redis.get(monthly_key)
                monthly_spend = float(val) if val else 0.0
                if monthly_spend + estimated_cost > monthly_limit:
                    raise GatewayException(
                        ProblemDetail(
                            type=GatewayErrorCode.BUDGET_EXCEEDED.problem_type_uri,
                            title="Monthly Budget Exceeded",
                            status=429,
                            detail=f"Monthly budget limit of ${monthly_limit:.2f} exceeded for tenant {tenant_id}. Current spend: ${monthly_spend:.2f}, estimated request cost: ${estimated_cost:.2f}",
                            code=GatewayErrorCode.BUDGET_EXCEEDED.value,
                            retryable=False,
                            extensions={
                                "limit": monthly_limit,
                                "current_spend": monthly_spend,
                                "estimated_cost": estimated_cost,
                                "period": "monthly",
                            },
                        )
                    )

        except GatewayException:
            raise
        except Exception as e:
            logger.warning(f"Error checking budget, failing open: {e}")

    async def record_actual_spend(
        self,
        tenant_id: str,
        cost_usd: float,
    ) -> None:
        """Record actual spend after a request has completed."""
        if not self.enabled or not self.redis or cost_usd <= 0:
            return

        try:
            now = datetime.now(timezone.utc)
            date_str = now.strftime("%Y%m%d")
            month_str = now.strftime("%Y%m")

            prefix = getattr(self.config, "prefix", "gw:budget")
            daily_key = f"{prefix}:{tenant_id}:daily:{date_str}"
            monthly_key = f"{prefix}:{tenant_id}:monthly:{month_str}"

            # Calculate daily TTL
            tomorrow = datetime(now.year, now.month, now.day, tzinfo=timezone.utc) + timedelta(days=1)
            daily_ttl = int((tomorrow - now).total_seconds()) + 3600

            # Calculate monthly TTL
            if now.month == 12:
                next_month = datetime(now.year + 1, 1, 1, tzinfo=timezone.utc)
            else:
                next_month = datetime(now.year, now.month + 1, 1, tzinfo=timezone.utc)
            monthly_ttl = int((next_month - now).total_seconds()) + 86400

            daily_limit = getattr(self.config, "daily_limit_usd", None) or getattr(self.config, "daily_budget_usd", 50.0)
            monthly_limit = getattr(self.config, "monthly_limit_usd", None) or getattr(self.config, "monthly_budget_usd", 1000.0)

            if self._budget_script:
                await self.redis.eval(
                    self._budget_script,
                    [daily_key],
                    [str(cost_usd), str(daily_limit), str(daily_ttl), str(int(now.timestamp()))],
                )
                await self.redis.eval(
                    self._budget_script,
                    [monthly_key],
                    [str(cost_usd), str(monthly_limit), str(monthly_ttl), str(int(now.timestamp()))],
                )
            else:
                await self.redis.incrbyfloat(daily_key, cost_usd)
                await self.redis.incrbyfloat(monthly_key, cost_usd)

        except Exception as e:
            logger.warning(f"Failed to record actual spend for tenant {tenant_id}: {e}")
