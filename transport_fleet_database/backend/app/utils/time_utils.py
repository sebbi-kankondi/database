from datetime import datetime, time
from typing import Optional


def parse_time(value) -> Optional[time]:
    if value is None:
        return None
    if isinstance(value, time):
        return value
    if isinstance(value, datetime):
        return value.time()

    text = str(value).strip()
    for fmt in ('%H:%M:%S', '%H:%M'):
        try:
            return datetime.strptime(text, fmt).time()
        except ValueError:
            continue
    return None


def valid_start_time(value: Optional[time]) -> Optional[time]:
    if value and value > time(5, 0, 0):
        return value
    return None


def valid_end_time(value: Optional[time]) -> Optional[time]:
    if value and value < time(3, 0, 0):
        return value
    return None
