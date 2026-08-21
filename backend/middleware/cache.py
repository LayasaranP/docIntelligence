import json
from typing import TypeVar, Callable
from upstash_redis import Redis

redis = Redis.from_env()

T = TypeVar("T")

def get_or_set_cache(
    key: str,
    fetch_fn: Callable[[], T],
    ttl_seconds: int = 300
) -> T:
    """
    Reads data from cache. On a miss or Redis failure, executes fetch_fn,
    caches the fresh result, and returns the data.
    """
    # 1. Try reading from cache
    try:
        cached_data = redis.get(key)
        if cached_data is not None:
            if isinstance(cached_data, str):
                try:
                    return json.loads(cached_data)
                except json.JSONDecodeError:
                    return cached_data
            return cached_data
    except Exception as e:
        return f"[Cache Read Failed] Key '{key}': {e}"

    fresh_data = fetch_fn()

    try:
        if fresh_data is not None:
            payload = json.dumps(fresh_data) if isinstance(fresh_data, (dict, list)) else fresh_data
            redis.set(key, payload, ex=ttl_seconds)
    except Exception as e:
        return f"[Cache Write Failed] Key '{key}': {e}"

    return fresh_data