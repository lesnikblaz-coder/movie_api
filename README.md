# Movie API

An asynchronous FastAPI gateway for The Movie Database (TMDB). Search for a title, browse popular films, or see what is trending today or this week. The API returns a consistent movie schema and caches repeated requests in Redis.

**Python 3.14 · FastAPI · HTTPX · Pydantic · Redis 8 · pytest**

## API at a glance

| Method and path | Query parameters | Cache TTL |
| --- | --- | --- |
| `GET /movies/search` | `query` (required), `include_adult`, `language`, `primary_release_year`, `page`, `region`, `year` | 5 minutes |
| `GET /movies/popular` | `language`, `page`, `region` | 1 hour |
| `GET /movies/trending` | `time_window` (`day` or `week`), `language` | 30 minutes |
| `GET /` | Returns `{"status":"ok"}` | — |

Language defaults to `en-US`, page to `1`, adult results to `false`, and the trending window to `day`. Each movie route returns an array of movies with the TMDB ID, localized and original titles, original language, overview, release date, popularity, vote average, and vote count. Search and popular accept a page number and return that page's movie array.

## Architecture

```mermaid
flowchart LR
    Request[HTTP request] --> API[FastAPI and Pydantic]
    API --> Limit[Redis-backed rate limiter]
    API --> Service[Movie service]
    Service --> Provider[Movie provider]
    Provider -->|Read and cache responses| Redis[(Redis)]
    Provider -->|On a cache miss| HTTPX[TMDB client]
    HTTPX --> TMDB[TMDB API]
```

- The [movie provider](app/providers/movie_provider.py) builds a cache key from the upstream path and sorted query parameters. Different pages, languages, filters, and trending windows receive separate entries. A cache hit bypasses the upstream request.
- The [movie service](app/services/movie_service.py) converts the upstream `results` array into typed Pydantic response objects. FastAPI's [lifespan](app/main.py) shares an HTTPX client and a Redis connection across requests.
- Each movie route applies a Redis-backed limit of 20 requests per 60 seconds through `fastapi-limiter`. TMDB connection failures return `503`, timeouts return `504`, and upstream HTTP errors preserve the upstream status code.

## Run locally

Install Docker with Compose and obtain a TMDB API Read Access Token.

```bash
git clone https://github.com/lesnikblaz-coder/movie_api.git
cd movie_api
```

Create `.env` in the repository root for Compose.

```dotenv
TMDB_API_TOKEN=replace-with-your-tmdb-read-access-token
REDIS_URL=redis://redis:6379
```

The API sends `TMDB_API_TOKEN` as an upstream Bearer token. `REDIS_URL` defaults to `redis://redis:6379`, and the application checks its Redis connection on startup. For a host-side Uvicorn run, export both variables in your shell or place them in `app/.env`, and point Redis at a host-reachable address.

```bash
docker compose up --build -d
curl http://localhost:8000/
```

Open [Swagger UI](http://localhost:8000/docs), [ReDoc](http://localhost:8000/redoc), or the [OpenAPI schema](http://localhost:8000/openapi.json).

### Example requests

```bash
curl "http://localhost:8000/movies/search?query=Blade%20Runner&year=1982"
curl "http://localhost:8000/movies/popular?language=en-US&page=2"
curl "http://localhost:8000/movies/trending?time_window=week"
```

## Tests

```bash
docker compose run --rm --build --no-deps app python -m pytest -q app/tests
```

The suite runs with mocked dependencies. Compose reads the root `.env`, while the tests themselves can run without live TMDB credentials or a Redis server.

| Tests | Covered behavior |
| --- | --- |
| [API](app/tests/test_api.py) | Search, popular, and trending routes through HTTPX's ASGI transport, with the service and limiter overridden. |
| [Provider](app/tests/test_movie_provider.py) | Cache hits and misses, the three TTLs, trending path construction, and upstream exception propagation. |
| [Service](app/tests/test_movie_service.py) | Request-to-provider delegation and response mapping. |
| [TMDB client](app/tests/test_tmdb_client.py) | HTTP success, timeout, connection failure, and upstream status errors. |
