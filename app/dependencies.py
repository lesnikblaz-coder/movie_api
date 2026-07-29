from fastapi import Depends, Request

from app.clients.movie_client import TMDBClient
from app.services.movie_service import MovieService

def get_client(request: Request) -> TMDBClient:
    return TMDBClient(
        client=request.app.state.http_client,
        redis=request.app.state.redis
    )

def get_service(client: TMDBClient = Depends(get_client)) -> MovieService:
    return MovieService(client)