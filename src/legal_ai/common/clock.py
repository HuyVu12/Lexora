"""Vietnam time, whatever the server's own time zone is: the law applies by the date in Vietnam, and a cloud server
usually runs in UTC, where it is still yesterday from midnight to 7 a.m. in Vietnam."""

from datetime import datetime, timedelta, timezone

VIETNAM = timezone(timedelta(hours=7), "UTC+7")  # Fixed: no daylight saving, so no tzdata package is needed on Windows.


def vietnam_now(moment=None):
    """`moment` (an aware datetime or an ISO string with its offset; default now) in Vietnam time."""
    if isinstance(moment, str):
        moment = datetime.fromisoformat(moment)
    return (moment or datetime.now(timezone.utc)).astimezone(VIETNAM)


def vietnam_today():
    return vietnam_now().date()
