from dataclasses import dataclass
from typing import Optional
from upstash_redis import Redis
from upstash_ratelimit import Ratelimit, SlidingWindow

redis = Redis.from_env()

ratelimit = Ratelimit(
    redis=redis,
    limiter=SlidingWindow(max_requests=10, window=10, unit="s"),
    prefix="app:ratelimit",
)

@dataclass
class RateLimitResult:
    allowed: bool
    limit: int
    remaining: int
    reset: int
    error: Optional[str] = None

def check_rate_limit(identifier: str) -> RateLimitResult:
    """
    Evaluates rate limit for a given identifier (e.g., IP address or User ID).
    Fails open on Redis errors so a database outage never breaks your API.
    """
    try:
        res = ratelimit.limit(identifier)
        return RateLimitResult(
            allowed=res.allowed,
            limit=res.limit,
            remaining=res.remaining,
            reset=res.reset,
        )
    except Exception as e:
        return RateLimitResult(
            allowed=True,
            limit=0,
            remaining=0,
            reset=0,
            error="Rate limiter service unavailable",
        )