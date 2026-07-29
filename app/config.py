import os

from dotenv import load_dotenv
from pathlib import Path

load_dotenv(Path(__file__).resolve().parent / ".env")

TMDB_API_TOKEN = os.getenv("TMDB_API_TOKEN")
REDIS_URL = os.getenv("REDIS_URL", "redis://redis:6379")