from __future__ import annotations

import logging
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from upstash_redis.asyncio import Redis
from upstash_ratelimit.asyncio import Ratelimit
from upstash_ratelimit import SlidingWindow

from llm_gateway.config.models import (
    RateLimitConfig,
    RateLimitTierConfig,
    SlidingWindowConfig,
    TokenBucketConfig,
)
from llm_gateway.middleware.base import (
    CallNext,
    GatewayRequest,
    GatewayResponse,
    Middleware,
)
from llm_gateway.errors.models import GatewayException, ProblemDetail
from llm_gateway.errors.codes import GatewayErrorCode

logger = logging.getLogger(__name__)


class RateLimiterMiddleware(Middleware):
    """Middleware for distributed hierarchical rate limiting using Upstash Redis."""

    def __init__(
        self,
        config: RateLimitConfig,
        redis: Optional[Redis] = None,
        ratelimit: Optional[Ratelimit] = None,
        redis_client: Optional[Redis] = None,
    ):
        self.config = config
        actual_redis = redis or redis_client
        if actual_redis is not None:
            self.redis = actual_redis
        else:
            try:
                self.redis = Redis.from_env()
            except Exception:
                self.redis = None

        self.ratelimit = ratelimit

        self._token_bucket_script_path = (
            Path(__file__).parent.parent / "scripts" / "token_bucket.lua"
        )
        self._token_bucket_script = ""
        self._load_scripts()

    def _load_scripts(self) -> None:
        """Load Lua scripts from disk."""
        try:
            if self._token_bucket_script_path.exists():
                self._token_bucket_script = self._token_bucket_script_path.read_text(
                    encoding="utf-8"
                )
        except Exception as e:
            logger.warning(f"Error loading token bucket Lua script: {e}")

    @property
    def name(self) -> str:
        return "rate_limiter"

    @property
    def enabled(self) -> bool:
        return getattr(self.config, "enabled", True)

    async def process_request(
        self, request: GatewayRequest, call_next: CallNext
    ) -> GatewayResponse:
        if not self.enabled or not self.redis:
            return await call_next(request)

        try:
            headers = await self._check_rate_limits(request)
        except GatewayException:
            raise
        except Exception as e:
            logger.warning(f"Rate limiting failed, failing open: {e}")
            headers = {}

        response = await call_next(request)

        # Inject rate limit headers if available
        if headers and response is not None:
            if response.metadata is None:
                response.metadata = {}
            if "headers" not in response.metadata:
                response.metadata["headers"] = {}
            response.metadata["headers"].update(headers)

        return response

    async def _check_rate_limits(self, request: GatewayRequest) -> Dict[str, str]:
        """Check all applicable rate limit tiers for the request."""
        headers: Dict[str, str] = {}

        # Extract tier configs
        tiers = {
            "organization": (getattr(request, "org_id", None) or "global", getattr(self.config, "organization", None)),
            "tenant": (getattr(request, "tenant_id", None) or "global", getattr(self.config, "tenant", None)),
            "api_key": (getattr(request, "api_key_id", None) or "global", getattr(self.config, "api_key", None)),
        }

        prefix = getattr(self.config, "prefix", "gw:rl")
        estimated_tokens = getattr(request, "max_tokens", 100) or 100

        most_restrictive_limit = float("inf")
        most_restrictive_remaining = float("inf")
        most_restrictive_reset = 0

        for tier_name, (identifier, tier_config) in tiers.items():
            if not tier_config:
                continue

            # 1. Check RPM (Sliding Window)
            rpm_cfg = getattr(tier_config, "rpm", None)
            if rpm_cfg and (getattr(rpm_cfg, "max_requests", 0) > 0 or getattr(rpm_cfg, "limit", 0) > 0):
                max_req = getattr(rpm_cfg, "max_requests", 0) or getattr(rpm_cfg, "limit", 60)
                win_sec = getattr(rpm_cfg, "window_seconds", 0) or getattr(rpm_cfg, "window_size_seconds", 60)

                allowed, remaining, reset = await self._check_rpm(
                    tier_name, identifier, max_req, win_sec, prefix
                )

                if not allowed:
                    raise GatewayException(
                        ProblemDetail(
                            type=GatewayErrorCode.GATEWAY_RATE_LIMIT.problem_type_uri,
                            title="Rate Limit Exceeded",
                            status=429,
                            detail=f"Rate limit (RPM) exceeded for {tier_name} tier '{identifier}'.",
                            code=GatewayErrorCode.GATEWAY_RATE_LIMIT.value,
                            retryable=True,
                            retry_after=max(1.0, (reset - int(time.time() * 1000)) / 1000.0) if reset > 1000000000000 else max(1.0, float(reset - time.time())),
                            extensions={
                                "X-RateLimit-Limit": max_req,
                                "X-RateLimit-Remaining": 0,
                                "X-RateLimit-Reset": reset,
                                "tier": tier_name,
                                "limit_type": "RPM",
                            },
                        )
                    )

                if max_req < most_restrictive_limit:
                    most_restrictive_limit = max_req
                    most_restrictive_remaining = remaining
                    most_restrictive_reset = reset

            # 2. Check TPM (Token Bucket via Lua)
            tpm_cfg = getattr(tier_config, "tpm", None)
            if tpm_cfg and getattr(tpm_cfg, "capacity", 0) > 0:
                capacity = getattr(tpm_cfg, "capacity", 100000)
                refill_rate = getattr(tpm_cfg, "refill_rate", capacity)
                refill_interval = getattr(tpm_cfg, "refill_interval_seconds", 60)

                allowed, remaining, reset = await self._check_tpm(
                    tier_name, identifier, capacity, refill_rate, refill_interval, estimated_tokens, prefix
                )

                if not allowed:
                    raise GatewayException(
                        ProblemDetail(
                            type=GatewayErrorCode.GATEWAY_RATE_LIMIT.problem_type_uri,
                            title="Token Rate Limit Exceeded",
                            status=429,
                            detail=f"Rate limit (TPM) exceeded for {tier_name} tier '{identifier}'.",
                            code=GatewayErrorCode.GATEWAY_RATE_LIMIT.value,
                            retryable=True,
                            retry_after=max(1.0, float(reset) - time.time()) if float(reset) > 1000 else 1.0,
                            extensions={
                                "X-RateLimit-Limit": capacity,
                                "X-RateLimit-Remaining": 0,
                                "X-RateLimit-Reset": reset,
                                "tier": tier_name,
                                "limit_type": "TPM",
                            },
                        )
                    )

        if most_restrictive_limit < float("inf"):
            headers["X-RateLimit-Limit"] = str(most_restrictive_limit)
            headers["X-RateLimit-Remaining"] = str(max(0, most_restrictive_remaining))
            headers["X-RateLimit-Reset"] = str(most_restrictive_reset)

        return headers

    async def _check_rpm(
        self, tier: str, identifier: str, limit: int, window: int, prefix: str
    ) -> Tuple[bool, int, int]:
        """Check sliding window RPM limit."""
        if self.ratelimit:
            res = await self.ratelimit.limit(f"{tier}:{identifier}")
            return res.allowed, getattr(res, "remaining", 0), getattr(res, "reset", 0)

        # Fallback to local sliding window using Upstash Ratelimit or Redis
        try:
            limiter = Ratelimit(
                redis=self.redis,
                limiter=SlidingWindow(max_requests=limit, window=window, unit="s"),
                prefix=f"{prefix}:{tier}:rpm",
            )
            res = await limiter.limit(identifier)
            return res.allowed, res.remaining, res.reset
        except Exception:
            # If sliding window class call fails, fail open
            return True, limit, int(time.time()) + window

    async def _check_tpm(
        self,
        tier: str,
        identifier: str,
        capacity: int,
        refill_rate: int,
        refill_interval: int,
        tokens_requested: int,
        prefix: str,
    ) -> Tuple[bool, int, Any]:
        """Check token bucket TPM limit using Lua script."""
        key = f"{prefix}:{tier}:{identifier}:tpm"
        now = time.time()

        if self._token_bucket_script and self.redis:
            res = await self.redis.eval(
                self._token_bucket_script,
                [key],
                [str(capacity), str(refill_rate), str(refill_interval), str(tokens_requested), str(now)],
            )
            # Result: [allowed (0/1), remaining, reset_at]
            allowed = bool(res[0] == 1 or res[0] == "1")
            remaining = int(res[1])
            reset_at = res[2]
            return allowed, remaining, reset_at

        return True, capacity, now + refill_interval
