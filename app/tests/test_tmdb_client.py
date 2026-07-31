import httpx
import pytest

from unittest.mock import MagicMock

from app import exceptions


async def test_fetch_success(
        tmdb_client,
        mock_http_client
):
    returned_data = {
        "results": [
            {
                "id": 123
            }
        ]
    }

    response = MagicMock()
    response.raise_for_status.return_value = None
    response.json.return_value = returned_data

    mock_http_client.get.return_value = response

    result = await tmdb_client.fetch(
        url="/movie/popular",
        params={"page": 1}
    )

    assert result == returned_data

    mock_http_client.get.assert_awaited_once_with(
        url="/movie/popular",
        params={"page": 1}
    )


async def test_fetch_timeout_error(
        tmdb_client,
        mock_http_client
):
    mock_http_client.get.side_effect = httpx.TimeoutException("Timeout")

    with pytest.raises(exceptions.MovieAPITimeoutError):
        await tmdb_client.fetch(
            url="/movie/popular",
            params={}
        )

async def test_fetch_connection_error(
        tmdb_client,
        mock_http_client
):
    mock_http_client.get.side_effect = httpx.ConnectError("Connection failed")

    with pytest.raises(exceptions.MovieAPIConnectionError):
        await tmdb_client.fetch(
            url="/movie/popular",
            params={}
        )

async def test_fetch_http_status_error(
        tmdb_client,
        mock_http_client
):
    response = MagicMock()
    response.status_code = 404
    response.text = "Not Found"

    mock_http_client.get.return_value = response

    response.raise_for_status.side_effect = httpx.HTTPStatusError(
        "Not Found",
        request=MagicMock(),
        response=response
    )

    with pytest.raises(exceptions.MovieAPIResponseError) as exc:
        await tmdb_client.fetch(
            url="/movie/popular",
            params={}
        )

    assert exc.value.status_code == 404
    assert exc.value.detail == "Not Found"