"""
Strongly typed configuration schemas for the LLM Gateway.

All gateway behaviour is controlled through these Pydantic v2 models.
They are loaded from YAML (see ``loader.py``) and validated at startup
so invalid configuration fails fast.
"""

from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Any

from pydantic import BaseModel, Field, model_validator


# ── Enums ─────────────────────────────────────────────────────────────


class JitterMode(str, Enum):
    """Jitter strategy for retry backoff."""
    FULL = "full"
    EQUAL = "equal"
    DECORRELATED = "decorrelated"


class DegradationStrategy(str, Enum):
    """Context-window degradation strategies."""
    TRUNCATE = "truncate"
    SUMMARIZE = "summarize"
    MODEL_DOWNGRADE = "model_downgrade"
    PROVIDER_DOWNGRADE = "provider_downgrade"


class GuardrailFailMode(str, Enum):
    """Behaviour when guardrail infrastructure fails."""
    FAIL_OPEN = "fail_open"
    FAIL_CLOSED = "fail_closed"


class TelemetrySinkType(str, Enum):
    """Supported telemetry sink backends."""
    QSTASH = "qstash"
    REDIS_STREAM = "redis_stream"
    CONSOLE = "console"


class OverloadPolicy(str, Enum):
    """What to do when the telemetry queue is full."""
    DROP_NEWEST = "drop_newest"
    DROP_OLDEST = "drop_oldest"
    SAMPLE = "sample"


# ── Rate Limiting ─────────────────────────────────────────────────────


class SlidingWindowConfig(BaseModel):
    """Upstash SlidingWindow rate-limit parameters."""
    max_requests: int = Field(default=60, ge=1, description="Max requests in the window.")
    window_seconds: int = Field(default=60, ge=1, description="Window duration in seconds.")


class TokenBucketConfig(BaseModel):
    """Redis Lua token-bucket parameters (used for TPM)."""
    capacity: int = Field(default=100_000, ge=1, description="Bucket capacity in tokens.")
    refill_rate: int = Field(default=100_000, ge=1, description="Tokens added per refill.")
    refill_interval_seconds: int = Field(default=60, ge=1, description="Seconds between refills.")


class RateLimitTierConfig(BaseModel):
    """Rate limits for a single hierarchy tier (org / tenant / api_key)."""
    rpm: SlidingWindowConfig | None = Field(default=None, description="Requests per minute.")
    tpm: TokenBucketConfig | None = Field(default=None, description="Tokens per minute.")


class RateLimitConfig(BaseModel):
    """Hierarchical rate-limit configuration."""
    enabled: bool = True
    organization: RateLimitTierConfig = Field(default_factory=RateLimitTierConfig)
    tenant: RateLimitTierConfig = Field(default_factory=RateLimitTierConfig)
    api_key: RateLimitTierConfig = Field(default_factory=RateLimitTierConfig)
    prefix: str = Field(default="gw:rl", description="Redis key prefix.")


# ── Budget ────────────────────────────────────────────────────────────


class BudgetConfig(BaseModel):
    """Daily and monthly spend caps."""
    enabled: bool = True
    daily_limit_usd: float = Field(default=50.0, ge=0, description="Daily USD cap.")
    monthly_limit_usd: float = Field(default=1000.0, ge=0, description="Monthly USD cap.")
    prefix: str = Field(default="gw:budget", description="Redis key prefix.")
    estimation_buffer_pct: float = Field(
        default=0.1, ge=0, le=1,
        description="Pre-request cost estimation safety margin (fraction).",
    )

    @model_validator(mode="after")
    def _monthly_gte_daily(self) -> BudgetConfig:
        if self.monthly_limit_usd < self.daily_limit_usd:
            raise ValueError("monthly_limit_usd must be >= daily_limit_usd")
        return self


# ── Circuit Breaker ───────────────────────────────────────────────────


class CircuitBreakerConfig(BaseModel):
    """Per-endpoint circuit breaker parameters."""
    enabled: bool = True
    failure_threshold_pct: float = Field(
        default=50.0, ge=0, le=100,
        description="Failure rate percentage to trip the circuit.",
    )
    min_samples: int = Field(
        default=10, ge=1,
        description="Minimum requests in the window before tripping.",
    )
    rolling_window_seconds: float = Field(default=30.0, gt=0)
    reset_timeout_seconds: float = Field(
        default=30.0, gt=0,
        description="Seconds in OPEN state before transitioning to HALF_OPEN.",
    )
    consecutive_429_threshold: int = Field(
        default=10, ge=1,
        description="Consecutive 429s treated as a trip-worthy failure burst.",
    )
    prefix: str = Field(default="gw:cb", description="Redis key prefix.")


# ── Retry Policy ──────────────────────────────────────────────────────


class RetryConfig(BaseModel):
    """Retry / backoff parameters."""
    enabled: bool = True
    max_retries: int = Field(default=3, ge=0)
    base_delay_seconds: float = Field(default=0.5, ge=0)
    max_delay_seconds: float = Field(default=30.0, ge=0)
    jitter: JitterMode = JitterMode.FULL
    retryable_status_codes: list[int] = Field(
        default_factory=lambda: [408, 429, 500, 502, 503, 504],
    )
    retry_non_idempotent: bool = Field(
        default=False,
        description="If True, also retry non-idempotent (streaming) requests.",
    )

    @model_validator(mode="after")
    def _max_gte_base(self) -> RetryConfig:
        if self.max_delay_seconds < self.base_delay_seconds:
            raise ValueError("max_delay_seconds must be >= base_delay_seconds")
        return self


# ── Fallback / Routing ────────────────────────────────────────────────


class ProviderModelTarget(BaseModel):
    """A specific provider:model endpoint."""
    provider: str
    model: str
    max_context_tokens: int = Field(default=128_000, ge=1)


class ContextDegradationConfig(BaseModel):
    """How to degrade when context is too large for the target."""
    strategies: list[DegradationStrategy] = Field(
        default_factory=lambda: [DegradationStrategy.TRUNCATE],
    )
    summarization_model: str | None = Field(
        default=None,
        description="Model to use for summarization strategy (if any).",
    )


class FallbackChainConfig(BaseModel):
    """Ordered list of provider:model targets for fallback routing."""
    targets: list[ProviderModelTarget] = Field(
        min_length=1,
        description="Ordered fallback cascade (primary first).",
    )
    context_degradation: ContextDegradationConfig = Field(
        default_factory=ContextDegradationConfig,
    )
    respect_circuit_state: bool = True
    respect_rate_limits: bool = True
    respect_cost_constraints: bool = True


# ── PII Redaction ─────────────────────────────────────────────────────


class PIIPatternConfig(BaseModel):
    """A named regex pattern for PII detection."""
    name: str
    pattern: str = Field(description="Python regex pattern.")
    replacement_prefix: str = Field(
        default="PII",
        description="Prefix used in the placeholder, e.g. <PII_EMAIL_1>.",
    )


class PIIDetectorConfig(BaseModel):
    """PII detection and masking settings."""
    enabled: bool = True
    use_ner: bool = Field(default=False, description="Enable spaCy NER (optional).")
    builtin_patterns: bool = Field(default=True, description="Use built-in regex patterns.")
    custom_patterns: list[PIIPatternConfig] = Field(default_factory=list)
    rehydration_ttl_seconds: int = Field(default=300, ge=0)
    encryption_key: str | None = Field(
        default=None,
        description="Fernet key for encrypting PII maps.  Generated if absent.",
    )
    prefix: str = Field(default="gw:pii", description="Redis key prefix.")


# ── Guardrails ────────────────────────────────────────────────────────


class GuardrailEntry(BaseModel):
    """Configuration for a single guardrail check."""
    name: str
    enabled: bool = True
    config: dict[str, Any] = Field(default_factory=dict)


class GuardrailPipelineConfig(BaseModel):
    """Input, output, and streaming guardrail settings."""
    enabled: bool = True
    fail_mode: GuardrailFailMode = GuardrailFailMode.FAIL_CLOSED
    input_guardrails: list[GuardrailEntry] = Field(default_factory=list)
    output_guardrails: list[GuardrailEntry] = Field(default_factory=list)
    streaming_guardrails: list[GuardrailEntry] = Field(default_factory=list)
    streaming_inspection_interval_chars: int = Field(
        default=500, ge=1,
        description="Characters between streaming guardrail inspections.",
    )
    streaming_max_buffer_chars: int = Field(
        default=50_000, ge=1,
        description="Max characters buffered for streaming guardrail inspection.",
    )


# ── LangSmith Observability ──────────────────────────────────────────


class LangSmithConfig(BaseModel):
    """LangSmith integration settings."""
    enabled: bool = True
    api_key: str | None = Field(default=None, description="LangSmith API key.")
    project: str = Field(default="llm-gateway", description="LangSmith project name.")
    endpoint: str = Field(default="https://api.smith.langchain.com")
    sampling_rate: float = Field(
        default=1.0, ge=0, le=1,
        description="Fraction of requests to trace (1.0 = all).",
    )
    capture_prompts: bool = Field(default=True, description="Log prompt content.")
    capture_responses: bool = Field(default=True, description="Log response content.")
    redact_pii_in_traces: bool = Field(
        default=True, description="Apply PII redaction before sending to LangSmith.",
    )
    max_string_length: int = Field(
        default=10_000, ge=0,
        description="Truncate prompt/response strings beyond this length in traces.",
    )


# ── Telemetry Sink ────────────────────────────────────────────────────


class TelemetrySinkConfig(BaseModel):
    """Async telemetry producer settings."""
    enabled: bool = True
    sink_type: TelemetrySinkType = TelemetrySinkType.CONSOLE
    batch_size: int = Field(default=50, ge=1)
    flush_interval_seconds: float = Field(default=5.0, gt=0)
    max_queue_size: int = Field(default=10_000, ge=1)
    max_retries: int = Field(default=3, ge=0)
    overload_policy: OverloadPolicy = OverloadPolicy.DROP_NEWEST
    sampling_rate: float = Field(default=1.0, ge=0, le=1)
    # QStash-specific
    qstash_token: str | None = None
    qstash_destination_url: str | None = None
    # Redis Streams-specific
    redis_stream_name: str = Field(default="gw:telemetry:stream")
    redis_stream_maxlen: int = Field(default=100_000, ge=1)


# ── Pricing Matrix ───────────────────────────────────────────────────


class PricingEntry(BaseModel):
    """Pricing for a specific provider:model combination."""
    provider: str
    model: str
    input_price_per_1m: float = Field(ge=0, description="USD per 1M input tokens.")
    output_price_per_1m: float = Field(ge=0, description="USD per 1M output tokens.")
    cached_input_price_per_1m: float = Field(
        default=0.0, ge=0,
        description="USD per 1M cached input tokens.",
    )
    effective_from: datetime | None = None
    effective_to: datetime | None = None
    currency: str = "USD"
    version: int = Field(default=1, ge=1)


class PricingConfig(BaseModel):
    """Collection of pricing entries."""
    entries: list[PricingEntry] = Field(default_factory=list)


# ── Middleware Enablement ─────────────────────────────────────────────


class MiddlewareEnablement(BaseModel):
    """Per-route / per-tenant middleware toggle."""
    rate_limit: bool = True
    budget_governor: bool = True
    pii_redaction: bool = True
    input_guardrails: bool = True
    output_guardrails: bool = True
    semantic_cache: bool = True
    circuit_breaker: bool = True
    retries: bool = True
    fallback_routing: bool = True
    streaming_interceptor: bool = True
    langsmith_observability: bool = True
    telemetry: bool = True


# ── Tenant Overrides ──────────────────────────────────────────────────


class TenantConfig(BaseModel):
    """Tenant-specific configuration overrides."""
    tenant_id: str
    org_id: str | None = None
    rate_limit: RateLimitTierConfig | None = None
    budget: BudgetConfig | None = None
    middleware: MiddlewareEnablement | None = None
    guardrails: GuardrailPipelineConfig | None = None
    fallback_chain: FallbackChainConfig | None = None
    langsmith: LangSmithConfig | None = None
    telemetry: TelemetrySinkConfig | None = None


# ── Root Gateway Config ──────────────────────────────────────────────


class GatewayConfig(BaseModel):
    """Root configuration model aggregating all gateway settings.

    Loaded from YAML at startup and optionally overridden per-tenant.
    """

    # ── Global defaults ───────────────────────────────────────────
    rate_limit: RateLimitConfig = Field(default_factory=RateLimitConfig)
    budget: BudgetConfig = Field(default_factory=BudgetConfig)
    circuit_breaker: CircuitBreakerConfig = Field(default_factory=CircuitBreakerConfig)
    retry: RetryConfig = Field(default_factory=RetryConfig)
    fallback_chains: dict[str, FallbackChainConfig] = Field(default_factory=dict)
    pii: PIIDetectorConfig = Field(default_factory=PIIDetectorConfig)
    guardrails: GuardrailPipelineConfig = Field(default_factory=GuardrailPipelineConfig)
    langsmith: LangSmithConfig = Field(default_factory=LangSmithConfig)
    telemetry: TelemetrySinkConfig = Field(default_factory=TelemetrySinkConfig)
    pricing: PricingConfig = Field(default_factory=PricingConfig)
    middleware: MiddlewareEnablement = Field(default_factory=MiddlewareEnablement)

    # ── Tenant overrides ──────────────────────────────────────────
    tenants: dict[str, TenantConfig] = Field(default_factory=dict)

    # ── Infrastructure ────────────────────────────────────────────
    upstash_redis_url: str | None = None
    upstash_redis_token: str | None = None

    def for_tenant(self, tenant_id: str | None) -> MiddlewareEnablement:
        """Resolve effective middleware enablement for a tenant."""
        if tenant_id and tenant_id in self.tenants:
            override = self.tenants[tenant_id].middleware
            if override is not None:
                return override
        return self.middleware

    def budget_for_tenant(self, tenant_id: str | None) -> BudgetConfig:
        """Resolve effective budget config for a tenant."""
        if tenant_id and tenant_id in self.tenants:
            override = self.tenants[tenant_id].budget
            if override is not None:
                return override
        return self.budget

    def rate_limit_for_tenant(
        self, tenant_id: str | None,
    ) -> RateLimitTierConfig | None:
        """Resolve tenant-level rate limit overrides."""
        if tenant_id and tenant_id in self.tenants:
            return self.tenants[tenant_id].rate_limit
        return self.rate_limit.tenant

    def fallback_chain_for(
        self, chain_name: str = "default",
    ) -> FallbackChainConfig | None:
        """Look up a named fallback chain."""
        return self.fallback_chains.get(chain_name)
