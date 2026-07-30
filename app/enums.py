from enum import StrEnum, IntEnum

class TimeWindow(StrEnum):
    DAY = "day"
    WEEK = "week"

class CacheTTL(IntEnum):
    SEARCH = 300
    TRENDING = 1800
    POPULAR = 3600