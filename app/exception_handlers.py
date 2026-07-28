from fastapi import FastAPI
from fastapi.responses import JSONResponse

from app import exceptions


def register_exception_handlers(app: FastAPI):

    @app.exception_handler(exceptions.MovieAPITimeoutError)
    async def timeout_handler(_, exc: exceptions.MovieAPITimeoutError):
        return JSONResponse(
            status_code=504,
            content={"detail": "TMDB request timed out."}
        )

    @app.exception_handler(exceptions.MovieAPIConnectionError)
    async def connection_handler(_, exc: exceptions.MovieAPIConnectionError):
        return JSONResponse(
            status_code=503,
            content={"detail": "Unable to connect to TMDB."}
        )

    @app.exception_handler(exceptions.MovieAPIResponseError)
    async def api_error_handler(_, exc: exceptions.MovieAPIResponseError):
        return JSONResponse(
            status_code=exc.status_code,
            content={"detail": exc.detail}
        )