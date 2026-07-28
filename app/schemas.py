from pydantic import BaseModel, Field

from app.enums import TimeWindow

class SearchRequest(BaseModel):
    query: str
    include_adult: bool = Field(default=False)
    language: str = Field(default="en-US")
    primary_release_year: str | None = Field(default=None)
    page: int = Field(default=1, ge=1)
    region: str | None = Field(default=None)
    year: str | None = Field(default=None)

class SearchResponse(BaseModel):
    id: int
    original_language: str
    original_title: str
    title: str
    overview: str
    popularity: float
    release_date: str
    vote_average: float
    vote_count: int

class PopularMoviesRequest(BaseModel):
    language: str = Field(default="en-US")
    page: int = Field(default=1, ge=1)
    region: str | None = Field(default=None)

class TrendingMoviesRequest(BaseModel):
    time_window: TimeWindow = Field(default=TimeWindow.DAY)
    language: str = Field(default="en-US")