import pytest


from app import exceptions
from app.enums import CacheTTL, TimeWindow


"""
Cache hit and cache miss tests
"""
async def test_get_data_cache_hit(
        provider,
        mock_tmdb_client,
        mock_cache,
        mock_movie_data
):
    cached_data = mock_movie_data

    mock_cache.get.return_value = cached_data

    result = await provider._get_data(
        url="/movie/popular",
        params={"page": 1},
        ttl=CacheTTL.POPULAR
    )

    assert result == cached_data

    mock_cache.get.assert_awaited_once()

    mock_tmdb_client.fetch.assert_not_awaited()

    mock_cache.set.assert_not_awaited()


async def test_get_data_cache_miss(
    provider,
    mock_tmdb_client,
    mock_cache,
    mock_movie_data
):
    mock_cache.get.return_value = None

    mock_tmdb_client.fetch.return_value = mock_movie_data

    result = await provider._get_data(
        url="/movie/popular",
        params={"page": 1},
        ttl=CacheTTL.POPULAR,
    )

    assert result == mock_movie_data

    mock_tmdb_client.fetch.assert_awaited_once_with(
        url="/movie/popular",
        params={"page": 1}
    )

    mock_cache.set.assert_awaited_once_with(
        cached_key='tmdb:movie_popular:{"page": 1}',
        data=mock_movie_data,
        ttl=CacheTTL.POPULAR
    )

    mock_cache.get.assert_awaited_once()


"""
TTL tests for search/popular/trending endpoints
"""
async def test_search_movies_uses_5_min_cache(
        provider,
        mock_cache,
        mock_tmdb_client,
        mock_movie_data
):
    mock_cache.get.return_value = None

    mock_tmdb_client.fetch.return_value = mock_movie_data

    await provider.search_movies(
        params={"query": "batman"}
    )

    assert mock_cache.set.call_args.kwargs["ttl"] == CacheTTL.SEARCH


async def test_popular_movies_uses_1_hour_cache(
        provider,
        mock_cache,
        mock_tmdb_client,
        mock_movie_data
):
    mock_cache.get.return_value = None

    mock_tmdb_client.fetch.return_value = mock_movie_data

    await provider.get_popular_movies(
        params={"page": 1}
    )

    assert mock_cache.set.call_args.kwargs["ttl"] == CacheTTL.POPULAR


async def test_trending_movies_uses_30_minute_cache(
        provider,
        mock_cache,
        mock_tmdb_client,
        mock_movie_data
):
    mock_cache.get.return_value = None

    mock_tmdb_client.fetch.return_value = mock_movie_data

    await provider.get_trending_movies(
        params={"time_window": TimeWindow.DAY}
    )

    assert mock_cache.set.call_args.kwargs["ttl"] == CacheTTL.TRENDING


"""
/trending time_window argument added to url path test
"""
async def test_trending_movies_moves_time_window_to_path(
        provider,
        mock_cache,
        mock_tmdb_client,
        mock_movie_data
):
    mock_cache.get.return_value = None

    await provider.get_trending_movies(
        params={
            "time_window": TimeWindow.DAY,
            "language": "en-US"
        }
    )

    mock_tmdb_client.fetch.assert_awaited_once_with(
        url="/trending/movie/day",
        params={
            "language": "en-US"
        }
    )


"""
HTTP error handling tests
"""
async def test_tmdb_timeout_error(
        provider,
        mock_tmdb_client,
        mock_cache
):
    mock_cache.get.return_value = None

    mock_tmdb_client.fetch.side_effect = exceptions.MovieAPITimeoutError()

    with pytest.raises(exceptions.MovieAPITimeoutError):
        await provider._get_data(
            url="/movie/popular",
            params={},
            ttl=CacheTTL.POPULAR
        )

async def test_tmdb_connection_error(
        provider,
        mock_tmdb_client,
        mock_cache
):
    mock_cache.get.return_value = None

    mock_tmdb_client.fetch.side_effect = exceptions.MovieAPIConnectionError()

    with pytest.raises(exceptions.MovieAPIConnectionError):
        await provider._get_data(
            url="/movie/popular",
            params={},
            ttl=CacheTTL.POPULAR
        )

async def test_tmdb_response_error(
        provider,
        mock_tmdb_client,
        mock_cache
):
    mock_cache.get.return_value = None

    mock_tmdb_client.fetch.side_effect = exceptions.MovieAPIResponseError(
        status_code=404,
        detail="Movie not found"
    )

    with pytest.raises(exceptions.MovieAPIResponseError) as exc_info:
        await provider._get_data(
            url="/movie/popular",
            params={},
            ttl=CacheTTL.POPULAR
        )

    assert exc_info.value.status_code == 404
    assert exc_info.value.detail == "Movie not found"