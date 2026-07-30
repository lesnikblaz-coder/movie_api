import httpx

from app import exceptions


class TMDBClient:
    def __init__(self, client: httpx.AsyncClient):
        self.client = client

    async def fetch(self, url: str, params: dict):
        try:
            response = await self.client.get(
                url=url,
                params=params
            )

            response.raise_for_status()

            return response.json()

        except httpx.TimeoutException as exc:
            raise exceptions.MovieAPITimeoutError from exc

        except httpx.ConnectError as exc:
            raise exceptions.MovieAPIConnectionError from exc

        except httpx.HTTPStatusError as exc:
            raise exceptions.MovieAPIResponseError(
                status_code=exc.response.status_code,
                detail=exc.response.text
            ) from exc