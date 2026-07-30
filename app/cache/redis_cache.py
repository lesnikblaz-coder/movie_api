import json

from redis.asyncio import Redis

from app.logging_config import logger
from app.enums import CacheTTL


class RedisCache:
    def __init__(self, redis: Redis):
        self.redis = redis

    async def get(self, cached_key: str):
        cached = await self.redis.get(cached_key)
        if cached:
            logger.debug("Cache hit: key=%s", cached_key)
            return json.loads(cached)

        logger.debug("Cache miss: key=%s", cached_key)
        return None

    async def set(self, cached_key: str, data, ttl: CacheTTL):
        logger.debug("ttl=%r type=%s", ttl, type(ttl))

        await self.redis.set(
            cached_key,
            json.dumps(data),
            ex=int(ttl)
        )

        logger.debug("Caching response: key=%s ttl=%s", cached_key, ttl)