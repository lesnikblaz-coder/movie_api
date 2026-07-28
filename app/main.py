from fastapi import FastAPI, Depends

from app import schemas
from app.dependencies import get_service
from app.services.movie_service import MovieService
from app.exception_handlers import register_exception_handlers

app = FastAPI()

register_exception_handlers(app)

@app.get("/", include_in_schema=False)
def root() -> dict[str, str]:
    return {"status": "ok"}

@app.get("/movies/search", response_model=list[schemas.SearchResponse])
async def search_movies(service: MovieService = Depends(get_service), request: schemas.SearchRequest = Depends()) -> list[schemas.SearchResponse]:
    return await service.search_movies(request)

@app.get("/movies/popular", response_model=list[schemas.SearchResponse])
async def get_popular_movies(service: MovieService = Depends(get_service), request: schemas.PopularMoviesRequest = Depends()) -> list[schemas.SearchResponse]:
    return await service.get_popular_movies(request)

@app.get("/movies/trending", response_model=list[schemas.SearchResponse])
async def get_trending_movies(service: MovieService = Depends(get_service), request: schemas.TrendingMoviesRequest = Depends()) -> list[schemas.SearchResponse]:
    return await service.get_trending_movies(request)