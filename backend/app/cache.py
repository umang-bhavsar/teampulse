import json
from typing import Any, Optional
import redis
from app.settings import settings

redis_client = redis.Redis.from_url(settings.redis_url, decode_responses=True)


def cache_get(key: str) -> Optional[Any]:
    raw = redis_client.get(key)
    if raw is None:
        return None
    return json.loads(raw)


def cache_set(key: str, value: Any, ttl_seconds: int) -> None:
    redis_client.setex(key, ttl_seconds, json.dumps(value, default=str))
