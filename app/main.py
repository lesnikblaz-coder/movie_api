from fastapi import FastAPI, Depends
from contextlib import asynccontextmanager
from fastapi_limiter.depends import RateLimiter

from app import schemas
from app.dependencies import get_service
from app.services.movie_service import MovieService
from app.exception_handlers import register_exception_handlers
from app.redis.rate_limit import init_rate_limiter

@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_rate_limiter(app)

    yield

app = FastAPI(
    lifespan=lifespan
)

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