import httpx
import os
import json

from pathlib import Path
from dotenv import load_dotenv

from app import exceptions
from app.clients.redis_client import redis
from app.logging_config import logger

load_dotenv(Path(__file__).resolve().parent / ".env")

TMDB_API_TOKEN = os.getenv("TMDB_API_TOKEN")

class TMDBClient:
    def __init__(self):
        self.client = httpx.AsyncClient(
            base_url="https://api.themoviedb.org/3",
            headers={
                "accept": "application/json",
                "Authorization": f"Bearer {TMDB_API_TOKEN}"
            },
            timeout=5,
        )

    async def _get_data(self, url: str, params: dict, ttl: int):
        try:
            cached_key = f"{url}:{json.dumps(params, sort_keys=True)}"

            # Try cache
            cached = await redis.get(cached_key)
            if cached:
                logger.info("Loaded data from cache")

                return json.loads(cached)

            # Call API
            response = await self.client.get(
                url=url,
                params=params
            )

            response.raise_for_status()

            data = response.json()

            # Save to cache
            logger.info("Saving data to cache")

            await redis.set(
                cached_key,
                json.dumps(data),
                ex=ttl
            )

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

    async def close(self):
        await self.client.aclose()