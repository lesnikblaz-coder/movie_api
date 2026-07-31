async def test_search_movies(
        client
):
    response = await client.get(
        url="/movies/search",
        params={
            "query": "Batman"
        }
    )

    assert response.status_code == 200

async def test_get_popular_movies(
        client
):
    response = await client.get(
        url="/movies/popular",
        params={} # has defaults
    )

    assert response.status_code == 200

async def test_get_trending_movies(
        client
):
    response = await client.get(
        url="/movies/trending",
        params={} # has defaults
    )

    assert response.status_code == 200