import json

from app.clients.tmdb_client import TMDBClient
from app.cache.redis_cache import RedisCache
from app.enums import CacheTTL


class MovieProvider:
    def __init__(self, tmdb: TMDBClient, cache: RedisCache):
        self.tmdb = tmdb
        self.cache = cache

    async def _get_data(self, url: str, params: dict, ttl: CacheTTL):
        cached_key = self.build_cache_key(
            url=url,
            params=params
        )

        # Check cache
        if cached := await self.cache.get(cached_key):
            return cached

        # Cache miss -> call API
        data = await self.tmdb.fetch(
            url=url,
            params=params
        )

        # Store cache
        await self.cache.set(
            cached_key=cached_key,
            data=data,
            ttl=ttl
        )

        return data

    async def search_movies(self, params: dict):
        return await self._get_data(
            url="/search/movie",
            params=params,
            ttl=CacheTTL.SEARCH
        )

    async def get_popular_movies(self, params: dict):
        return await self._get_data(
            url="/movie/popular",
            params=params,
            ttl=CacheTTL.POPULAR
        )

    async def get_trending_movies(self, params: dict):
        query_params = params.copy()
        path_params = query_params.pop("time_window")

        return await self._get_data(
            url=f"/trending/movie/{path_params}",
            params=query_params,
            ttl=CacheTTL.TRENDING
        )

    @staticmethod
    def build_cache_key(url: str, params: dict) -> str:
        return (
            f"tmdb:"
            f"{url.strip("/").replace("/", "_")}:"
            f"{json.dumps(params, sort_keys=True)}"
        )