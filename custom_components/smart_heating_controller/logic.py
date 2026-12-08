from __future__ import annotations

from datetime import datetime, time


def normalize_source(value: str | None) -> str | None:
    """Normalize supported recommended-source sensor values."""
    if not value:
        return None
    normalized = " ".join(value.strip().casefold().replace("_", " ").replace("-", " ").split())
    if normalized in {"pelletkachel", "pellet stove", "pelletstove", "pellet"}:
        return "pellet"
    if normalized in {"air conditioning", "air conditioner", "airco", "ac"}:
        return "air_conditioner"
    return None


def parse_time(value: str) -> time:
    """Parse a Home Assistant time selector value."""
    return time.fromisoformat(value)


def is_within_window(now: datetime, start: str, end: str) -> bool:
    """Return whether local wall-clock time is inside a daily window."""
    start_time = parse_time(start)
    end_time = parse_time(end)
    current = now.timetz().replace(tzinfo=None)
    if start_time == end_time:
        return True
    if start_time < end_time:
        return start_time <= current < end_time
    return current >= start_time or current < end_time
