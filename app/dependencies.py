from fastapi import Depends

from app.clients.movie_client import TMDBClient
from app.services.movie_service import MovieService

def get_client():
    return TMDBClient()

def get_service(client: TMDBClient = Depends(get_client)):
    return MovieService(client)