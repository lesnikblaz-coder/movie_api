from app import schemas

async def test_search_movies(mock_client, service, movie_json):
    mock_client.search_movies.return_value = {
        "results": [movie_json]
    }

    result = await service.search_movies(
        request=schemas.SearchRequest(query="Batman")
    )

    assert len(result) == 1
    assert result[0].title == "Batman"

    mock_client.search_movies.assert_awaited_once()

async def test_get_popular_movies(mock_client, service, movie_json):
    mock_client.get_popular_movies.return_value = {
        "results": [movie_json]
    }

    result = await service.get_popular_movies(
        request=schemas.PopularMoviesRequest()
    )

    assert len(result) == 1
    assert result[0].title == "Batman"

    mock_client.get_popular_movies.assert_awaited_once()

async def test_get_trending_movies(mock_client, service, movie_json):
    mock_client.get_trending_movies.return_value = {
        "results": [movie_json]
    }

    result = await service.get_trending_movies(
        request=schemas.TrendingMoviesRequest()
    )

    assert len(result) == 1
    assert result[0].title == "Batman"

    mock_client.get_trending_movies.assert_awaited_once()