from app import schemas
from app.providers.movie_provider import MovieProvider
from app.logging_config import logger

class MovieService:
    def __init__(self, provider: MovieProvider):
        self.provider = provider

    @staticmethod
    async def _execute(request, client_method):
        params = request.model_dump(exclude_none=True)

        result_json = await client_method(params=params)

        return [
            schemas.SearchResponse.model_validate(movie)
            for movie in result_json["results"]
        ]

    async def search_movies(self, request: schemas.SearchRequest):
        logger.info(
            "Search movies: query=%s, include_adult=%s",
            request.query,
            request.include_adult
        )

        return await self._execute(request=request, client_method=self.provider.search_movies)

    async def get_popular_movies(self, request: schemas.PopularMoviesRequest):
        logger.info(
            "Get popular movies: lang=%s, page=%s, region=%s",
            request.language,
            request.page,
            request.region
        )

        return await self._execute(request=request, client_method=self.provider.get_popular_movies)

    async def get_trending_movies(self, request: schemas.TrendingMoviesRequest):
        logger.info(
            "Trending movies: time_window=%s, lang=%s",
            request.time_window,
            request.language
        )

        return await self._execute(request=request, client_method=self.provider.get_trending_movies)