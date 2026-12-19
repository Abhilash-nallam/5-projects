from datetime import datetime, timezone


def format_local_datetime(value: datetime) -> str:
    timestamp = value
    if timestamp.tzinfo is None:
        timestamp = timestamp.replace(tzinfo=timezone.utc)
    return timestamp.astimezone().strftime("%d %b %Y, %I:%M %p")
