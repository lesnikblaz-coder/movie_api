import httpx
import os

from dotenv import load_dotenv
from fastapi import FastAPI, Depends
from contextlib import asynccontextmanager
from fastapi_limiter.depends import RateLimiter
from pathlib import Path
from redis.asyncio import Redis
from fastapi_limiter import FastAPILimiter

from app import schemas
from app.dependencies import get_service
from app.services.movie_service import MovieService
from app.exception_handlers import register_exception_handlers

load_dotenv(Path(__file__).resolve().parent / ".env")

TMDB_API_TOKEN = os.getenv("TMDB_API_TOKEN")
REDIS_URL = os.getenv("REDIS_URL", "redis://redis:6379")

@asynccontextmanager
async def lifespan(lifespan_app: FastAPI):
    http_client = httpx.AsyncClient(
        base_url="https://api.themoviedb.org/3",
        headers={
            "accept": "application/json",
            "Authorization": f"Bearer {TMDB_API_TOKEN}"
        },
        timeout=5.0
    )

    redis = Redis.from_url(
        url=REDIS_URL,
        decode_responses=True
    )

    lifespan_app.state.http_client = http_client
    lifespan_app.state.redis = redis

    await FastAPILimiter.init(redis)

    yield

    await http_client.aclose()
    await redis.aclose()

app = FastAPI(lifespan=lifespan)

register_exception_handlers(app)

base_rate_limit = RateLimiter(times=20, seconds=60)

@app.get("/", include_in_schema=False)
def root(_: None = Depends(base_rate_limit)) -> dict[str, str]:
    return {"status": "ok"}

@app.get("/movies/search", response_model=list[schemas.SearchResponse])
async def search_movies(service: MovieService = Depends(get_service), request: schemas.SearchRequest = Depends(), _: None = Depends(base_rate_limit)) -> list[schemas.SearchResponse]:
    return await service.search_movies(request)

@app.get("/movies/popular", response_model=list[schemas.SearchResponse])
async def get_popular_movies(service: MovieService = Depends(get_service), request: schemas.PopularMoviesRequest = Depends(), _: None = Depends(base_rate_limit)) -> list[schemas.SearchResponse]:
    return await service.get_popular_movies(request)

@app.get("/movies/trending", response_model=list[schemas.SearchResponse])
async def get_trending_movies(service: MovieService = Depends(get_service), request: schemas.TrendingMoviesRequest = Depends(), _: None = Depends(base_rate_limit)) -> list[schemas.SearchResponse]:
    return await service.get_trending_movies(request)