# Production-Grade LLM Gateway

A high-throughput, low-latency, multi-tenant LLM Gateway built with Python 3.12, FastAPI, Upstash Redis/RateLimit, QStash, and LangSmith. Designed with a strict **<5 ms overhead latency budget** (excluding upstream LLM execution).

---

## Architecture Overview

```
                      Client Request
                            │
                            ▼
              ┌───────────────────────────┐
              │     LLM Gateway Ingress   │
              └─────────────┬─────────────┘
                            │
              ┌─────────────▼─────────────┐
              │  Authentication & Tenant  │
              └─────────────┬─────────────┘
                            │
              ┌─────────────▼─────────────┐
              │ Rate Limiter & Budget Gov │  ◄── Upstash Redis / Lua Scripts
              └─────────────┬─────────────┘
                            │
              ┌─────────────▼─────────────┐
              │ PII Redaction / Encrypt   │  ◄── Fernet Encryption in Redis
              └─────────────┬─────────────┘
                            │
              ┌─────────────▼─────────────┐
              │   Pre-Request Guardrails  │  ◄── Prompt Injection / Moderation
              └─────────────┬─────────────┘
                            │
              ┌─────────────▼─────────────┐
              │    Semantic Cache Check   │  ◄── Qdrant Vector + Exact Match
              └─────────────┬─────────────┘
                            │
              ┌─────────────▼─────────────┐
              │ Adaptive Router & CB Gate │  ◄── Rolling Window Circuit Breakers
              └─────────────┬─────────────┘
                            │
              ┌─────────────▼─────────────┐
              │ Multi-Provider Execution  │  ◄── OpenAI / Anthropic / Google / Groq
              └─────────────┬─────────────┘
                            │
              ┌─────────────▼─────────────┐
              │ Streaming (SSE) / Egress  │  ◄── Zero-buffer + TTFT / ITL Tap
              └─────────────┬─────────────┘
                            │
              ┌─────────────▼─────────────┐
              │  Post-Response Guardrails │
              └─────────────┬─────────────┘
                            │
              ┌─────────────▼─────────────┐
              │   PII Secure Rehydration  │
              └─────────────┬─────────────┘
                            │
              ┌─────────────▼─────────────┐
              │ Async Telemetry & Tracing │  ◄── LangSmith + QStash / Redis Stream
              └─────────────┬─────────────┘
                            │
                            ▼
                     Client Response
```

---

## Key Modules & Capabilities

### 1. Multi-Tenant Distributed Rate Limiter & Budget Governor
- **Algorithms**: Sliding Window (RPM) via Upstash RateLimit and atomic Token Bucket (TPM) via custom Redis Lua scripts.
- **Granular Controls**: Independent enforcement by Organization, Tenant, and API Key with hierarchical policy inheritance (most restrictive applies).
- **Budget Enforcement**: Hard daily and monthly USD caps calculated dynamically from exact input/output/cached token usage and the versioned pricing matrix.
- **Standardized Response**: RFC 7807 problem details with `X-RateLimit-Limit`, `X-RateLimit-Remaining`, `X-RateLimit-Reset`, and `Retry-After` headers.

### 2. Circuit Breaker, Retries & Adaptive Fallback Routing
- **Per-Endpoint Circuit Breaker**: Independent `CLOSED`, `OPEN`, `HALF_OPEN` state per provider/model target (e.g. `openai:gpt-4o`, `google:gemini-2.5-flash`).
- **Rolling Window Failure Detection**: Configurable trip threshold (e.g. >=50% failures over rolling 30-second window, consecutive 429 burst detection).
- **Atomic Half-Open Probes**: Exactly one concurrent probe request allowed during recovery via asyncio locks.
- **Idempotent Retry Policy**: Exponential backoff with full, equal, or decorrelated jitter, honoring `Retry-After` headers.
- **Adaptive Fallback Cascades**: Primary -> Secondary -> Tertiary fallback paths incorporating health, latency EWMA, circuit states, and capacity signals.
- **Context-Window Degradation**: Automatic prompt truncation and model downgrade when prompts exceed context limits.

### 3. In-Flight Streaming (SSE) Interceptor
- **Zero-Buffer Forwarding**: Immediate chunk emission to client without buffering delays.
- **Concurrent Metrics**: Non-blocking side-channel calculation of **Time To First Token (TTFT)**, **Inter-Token Latency (ITL)**, token counts, and chunk statistics.
- **Async Streaming Guardrails**: Background sliding window inspection of streamed text with fast-fail cancellation if critical violations occur.

### 4. Security, PII Redaction & Guardrail Pipeline
- **PII Detection & Masking**: Regex detection for SSNs, emails, phone numbers, API keys, private keys, and credit cards with optional NER support.
- **Encrypted Session Rehydration**: Session-isolated rehydration maps encrypted using Fernet (AES-128-CBC) in Redis with automatic TTL expiry.
- **Pluggable Guardrail Actions**: `ALLOW`, `BLOCK`, `REDACT`, `TRANSFORM`, `ESCALATE` with normalized RFC 7807 problem details on rejection.

### 5. Distributed Observability & LangSmith Integration
- **Primary LLM Tracing**: Direct integration with **LangSmith** SDK via `RunTree` and `@traceable` for full request/prompt/response lifecycle visibility.
- **OpenTelemetry Compatible**: Middleware duration spans and request correlation IDs (`X-Request-ID`, `X-Correlation-ID`).
- **Privacy Filters**: Automatic redaction of sensitive credentials, API keys, and PII from telemetry before dispatch.

### 6. Asynchronous Telemetry Sink
- **Zero Request-Path Blocking**: Buffered in-memory producer with background batch publishing.
- **Pluggable Sinks**: **QStash** (Upstash async message queue), **Redis Streams** (`XADD` with maxlen trimming), and local Console logger.
- **Backpressure & Dead-Letter**: Configurable overload policies (`drop_newest`, `drop_oldest`, `sample`) with dead-letter fallback.

### 7. Cost & Pricing Engine
- **Dynamic Cost Accounting**: Calculates exact per-request USD costs from input tokens, output tokens, and cached tokens.
- **Versioned Matrix**: In-memory thread-safe pricing matrix supporting historical validity dates (`effective_from`, `effective_to`).

---

## Configuration

Configuration is defined using strongly typed Pydantic models and loaded from YAML or environment variables.

Example `gateway_config.yaml`:

```yaml
# Infrastructure
upstash_redis_url: "${UPSTASH_REDIS_REST_URL}"
upstash_redis_token: "${UPSTASH_REDIS_REST_TOKEN}"

# Rate Limiting
rate_limit:
  enabled: true
  organization:
    rpm: { max_requests: 1000, window_seconds: 60 }
    tpm: { capacity: 1000000, refill_rate: 1000000, refill_interval_seconds: 60 }
  tenant:
    rpm: { max_requests: 200, window_seconds: 60 }
    tpm: { capacity: 200000, refill_rate: 200000, refill_interval_seconds: 60 }

# Budget
budget:
  enabled: true
  daily_limit_usd: 50.0
  monthly_limit_usd: 1000.0

# Circuit Breaker & Retries
circuit_breaker:
  failure_threshold_pct: 50.0
  rolling_window_seconds: 30.0
  reset_timeout_seconds: 30.0
retry:
  max_retries: 3
  jitter: "full"

# Fallback Routing
fallback_chains:
  default:
    targets:
      - provider: "google"
        model: "gemini-2.5-flash"
      - provider: "groq"
        model: "qwen/qwen3.6-27b"

# Observability
langsmith:
  enabled: true
  project: "llm-gateway"
  sampling_rate: 1.0

# Telemetry
telemetry:
  enabled: true
  sink_type: "qstash"
  qstash_token: "${QSTASH_TOKEN}"
```

---

## Running & Testing

### Run Tests
```bash
# Run full test suite (Unit, Integration, Concurrency, Performance)
pytest tests/ -v

# Run performance benchmarks
pytest tests/performance/ -v
```

### Run Gateway Server
```bash
uvicorn llm_gateway.gateway:app --host 0.0.0.0 --port 8000 --workers 4
```

---

## Latency & Performance Budget

- **Target**: <5 ms gateway overhead (excluding upstream LLM network I/O).
- **Techniques**:
  - Purely async non-blocking pipeline.
  - Cached pricing, configuration, and in-memory circuit breaker reads.
  - Atomic Redis Lua execution for single round-trip distributed state.
  - Non-blocking async telemetry producers with bounded queues.
