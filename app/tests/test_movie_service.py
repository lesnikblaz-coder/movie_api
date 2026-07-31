from unittest.mock import AsyncMock

from app.schemas import (
    SearchRequest,
    PopularMoviesRequest,
    TrendingMoviesRequest
)

async def test_search_movies(
        service,
        mock_provider,
        mock_movie_data
):
    mock_provider.search_movies.return_value = mock_movie_data

    request = SearchRequest(
        query="batman"
    )

    result = await service.search_movies(
        request=request
    )

    mock_provider.search_movies.assert_awaited_once_with(
        params=request.model_dump(exclude_none=True)
    )

    assert len(result) == 1
    assert result[0].id == 1
    assert result[0].title == "Batman"

async def test_get_popular_movies(
        service,
        mock_provider,
        mock_movie_data
):
    mock_provider.get_popular_movies.return_value = mock_movie_data

    request = PopularMoviesRequest(
        # has defaults
    )

    result = await service.get_popular_movies(
        request=request
    )

    mock_provider.get_popular_movies.assert_awaited_once_with(
        params=request.model_dump(exclude_none=True)
    )

    assert len(result) == 1
    assert result[0].id == 1
    assert result[0].title == "Batman"

async def test_get_trending_movies(
        service,
        mock_provider,
        mock_movie_data
):
    mock_provider.get_trending_movies.return_value = mock_movie_data

    request = TrendingMoviesRequest(
        # has defaults
    )

    result = await service.get_trending_movies(
        request=request
    )

    mock_provider.get_trending_movies.assert_awaited_once_with(
        params=request.model_dump(exclude_none=True)
    )

    assert len(result) == 1
    assert result[0].id == 1
    assert result[0].title == "Batman"

async def test_execute_converts_json_to_models(
        service,
        mock_movie_data
):
    client_method = AsyncMock(
        return_value=mock_movie_data
    )

    request = SearchRequest(query="batman")

    result = await service._execute(
        request=request,
        client_method=client_method
    )

    client_method.assert_awaited_once_with(
        params=request.model_dump(exclude_none=True)
    )

    assert len(result) == 1
    assert result[0].id == 1
    assert result[0].title == "Batman"