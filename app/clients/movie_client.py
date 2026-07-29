import httpx
import json

from redis.asyncio import Redis

from app import exceptions
from app.logging_config import logger

class TMDBClient:
    def __init__(self, client: httpx.AsyncClient, redis: Redis):
        self.client = client
        self.redis = redis

    async def _get_data(self, url: str, params: dict, ttl: int):
        try:
            cached_key = (
                f"tmdb:"
                f"{url.strip("/").replace("/", "_")}:"
                f"{json.dumps(params, sort_keys=True)}"
            )

            # Try cache
            cached = await self.redis.get(cached_key)
            if cached:
                logger.debug("Cache hit: key=%s", cached_key)
                return json.loads(cached)

            # Cache miss -> call API
            response = await self.client.get(
                url=url,
                params=params
            )

            response.raise_for_status()

            data = response.json()

            logger.debug("Cache miss: key=%s", cached_key)

            # Store in cache with ttl
            await self.redis.set(
                cached_key,
                json.dumps(data),
                ex=ttl
            )

            logger.debug("Caching response: key=%s ttl=%s", cached_key, ttl)

            return data

        except httpx.TimeoutException as exc:
            raise exceptions.MovieAPITimeoutError from exc

        except httpx.ConnectError as exc:
            raise exceptions.MovieAPIConnectionError from exc

        except httpx.HTTPStatusError as exc:
            raise exceptions.MovieAPIResponseError(
                status_code=exc.response.status_code,
                detail=exc.response.text
            ) from exc

    async def search_movies(self, params: dict):
        return await self._get_data(
            url="/search/movie",
            params=params,
            ttl=300
        )

    async def get_popular_movies(self, params: dict):
        return await self._get_data(
            url="/movie/popular",
            params=params,
            ttl=3600
        )

    async def get_trending_movies(self, params: dict):
        query_params = params.copy()
        path_params = query_params.pop("time_window")

        return await self._get_data(
            url=f"/trending/movie/{path_params}",
            params=query_params,
            ttl=1800
        )