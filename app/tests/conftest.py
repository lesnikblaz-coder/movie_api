import pytest
from unittest.mock import AsyncMock

from app.services.movie_service import MovieService

@pytest.fixture
def mock_client():
    return AsyncMock()

@pytest.fixture
def service(mock_client):
    return MovieService(mock_client)

@pytest.fixture()
def movie_json():
    return {
        "id": 1,
        "title": "Batman",
        "original_title": "Batman",
        "original_language": "en",
        "overview": "Dark Knight",
        "poster_path": "/batman.jpg",
        "release_date": "2022-01-01",
        "popularity": 123.45,
        "vote_average": 8.5,
        "vote_count": 4500,
    }