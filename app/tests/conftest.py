import pytest
import pytest_asyncio

from unittest.mock import AsyncMock, MagicMock
from httpx import AsyncClient, ASGITransport

from app.clients.tmdb_client import TMDBClient
from app.dependencies import get_provider, get_service
from app.providers.movie_provider import MovieProvider
from app.services.movie_service import MovieService
from app.main import app, base_rate_limit


@pytest.fixture()
def mock_tmdb_client():
    client = MagicMock()
    client.fetch = AsyncMock()
    return client

@pytest.fixture()
def mock_http_client():
    client = MagicMock()
    client.get = AsyncMock()
    return client

@pytest.fixture()
def tmdb_client(mock_http_client):
    return TMDBClient(mock_http_client)

@pytest.fixture()
def mock_cache():
    cache = MagicMock()
    cache.get = AsyncMock()
    cache.set = AsyncMock()
    return cache

@pytest.fixture()
def provider(mock_tmdb_client, mock_cache):
    return MovieProvider(
        tmdb=mock_tmdb_client,
        cache=mock_cache
    )

@pytest.fixture()
def mock_provider():
    provider = MagicMock()

    provider.search_movies = AsyncMock()
    provider.get_popular_movies = AsyncMock()
    provider.get_trending_movies = AsyncMock()

    return provider

@pytest.fixture()
def service(mock_provider):
    return MovieService(mock_provider)

@pytest.fixture()
def mock_service():
    service = MagicMock()

    service.search_movies = AsyncMock(
        return_value=[]
    )

    service.get_popular_movies = AsyncMock(
        return_value=[]
    )

    service.get_trending_movies = AsyncMock(
        return_value=[]
    )

    return service

@pytest_asyncio.fixture()
async def client(
        provider,
        mock_service
):
    def override_get_provider():
        return provider

    def override_rate_limit():
        return None

    def override_get_service():
        return mock_service

    app.dependency_overrides[get_provider] = override_get_provider
    app.dependency_overrides[base_rate_limit] = override_rate_limit
    app.dependency_overrides[get_service] = override_get_service

    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://tests"
    ) as test_client:
        yield test_client

    app.dependency_overrides.clear()

@pytest.fixture()
def mock_movie_data():
    return {
        "results": [
            {
                "id": 1,
                "original_language": "en-US",
                "original_title": "Batman",
                "title": "Batman",
                "overview": "Dark Knight",
                "popularity": 123.45,
                "release_date": "2022-01-01",
                "vote_average": 8.5,
                "vote_count": 4500
            }
        ]
    }