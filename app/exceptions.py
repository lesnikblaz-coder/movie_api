class MovieAPIError(Exception):
    """Base exception for TMDB-related errors."""

class MovieAPITimeoutError(MovieAPIError):
    """TMDB request timed out."""

class MovieAPIConnectionError(MovieAPIError):
    """Couldn't connect to TMDB."""

class MovieAPIResponseError(MovieAPIError):
    def __init__(self, status_code: int, detail: str):
        self.status_code = status_code
        self.detail = detail