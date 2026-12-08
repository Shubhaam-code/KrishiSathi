"""Redis-backed caching service with automatic TTL in-memory fallback."""

from __future__ import annotations

import hashlib
import json
import logging
import time
from typing import Any, Dict, Optional

from redis.asyncio import Redis

logger = logging.getLogger("krishisathi.cache")


def build_cache_key(namespace: str, payload: Any) -> str:
    """Create a deterministic cache key for structured query inputs."""
    serialized = json.dumps(payload, sort_keys=True, default=str)
    digest = hashlib.sha256(serialized.encode("utf-8")).hexdigest()[:16]
    return f"krishisathi:{namespace}:{digest}"


class CacheService:
    """Unified async JSON cache supporting Redis with in-memory TTL fallback."""

    def __init__(self, redis_url: str, default_ttl_seconds: int = 300) -> None:
        self._redis_url = redis_url
        self._default_ttl = default_ttl_seconds
        self._redis: Optional[Redis] = None
        self._redis_unavailable = False
        self._memory_store: Dict[str, tuple[float, str]] = {}

    def _get_redis(self) -> Optional[Redis]:
        if self._redis_unavailable:
            return None
        if self._redis is None:
            self._redis = Redis.from_url(
                self._redis_url,
                encoding="utf-8",
                decode_responses=True,
                socket_connect_timeout=0.5,
                socket_timeout=0.5,
            )
        return self._redis

    async def get_json(self, key: str) -> Optional[Any]:
        """Fetch a cached JSON-serializable value by key."""
        client = self._get_redis()
        if client is not None:
            try:
                raw = await client.get(key)
                if raw is not None:
                    return json.loads(raw)
                return None
            except Exception as exc:
                logger.debug("Redis unavailable, falling back to memory cache: %s", exc)
                self._redis_unavailable = True

        entry = self._memory_store.get(key)
        if entry is None:
            return None
        expires_at, raw_json = entry
        if time.monotonic() > expires_at:
            self._memory_store.pop(key, None)
            return None
        return json.loads(raw_json)

    async def set_json(self, key: str, value: Any, ttl_seconds: Optional[int] = None) -> None:
        """Store a JSON-serializable value with TTL."""
        ttl = ttl_seconds or self._default_ttl
        serialized = json.dumps(value, default=str)

        client = self._get_redis()
        if client is not None:
            try:
                await client.set(key, serialized, ex=ttl)
                return
            except Exception as exc:
                logger.debug("Redis write failed, using memory cache: %s", exc)
                self._redis_unavailable = True

        self._memory_store[key] = (time.monotonic() + ttl, serialized)

    async def delete(self, key: str) -> None:
        """Remove a key from Redis and local fallback storage."""
        self._memory_store.pop(key, None)
        client = self._get_redis()
        if client is not None:
            try:
                await client.delete(key)
            except Exception:
                self._redis_unavailable = True

    async def ping(self) -> str:
        """Report active cache backend ('redis' or 'memory_fallback')."""
        client = self._get_redis()
        if client is not None:
            try:
                if await client.ping():
                    return "redis"
            except Exception:
                self._redis_unavailable = True
        return "memory_fallback"

    async def close(self) -> None:
        """Close the Redis client pool if initialized."""
        if self._redis is not None:
            await self._redis.aclose()
            self._redis = None
