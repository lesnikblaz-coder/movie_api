from fastapi import FastAPI
from fastapi_limiter import FastAPILimiter

from app.redis.client import redis

async def init_rate_limiter(app: FastAPI):
    await FastAPILimiter.init(
        redis
    )