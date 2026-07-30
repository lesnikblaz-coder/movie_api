from fastapi import Depends, Request

from app.providers.movie_provider import MovieProvider
from app.services.movie_service import MovieService
from app.clients.tmdb_client import TMDBClient
from app.cache.redis_cache import RedisCache

def get_provider(request: Request) -> MovieProvider:
    tmdb = TMDBClient(request.app.state.http_client)
    cache = RedisCache(request.app.state.redis)

    return MovieProvider(
        tmdb=tmdb,
        cache=cache
    )

def get_service(provider: MovieProvider = Depends(get_provider)) -> MovieService:
    return MovieService(provider)