from redis.asyncio import Redis

redis = Redis.from_url(
    "redis://redis:6379",
    decode_responses=True
)