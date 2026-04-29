import datetime


def utc_now_datetime() -> datetime.datetime:
    return datetime.datetime.now(datetime.UTC)


def convert_date_to_datetime(date: datetime.date | None) -> datetime.datetime | None:
    if date is None:
        return None
    return datetime.datetime.combine(date, datetime.datetime.min.time(), datetime.UTC)


def nta_strptime_to_dt_utc(date: str | None, format: str) -> datetime.datetime | None:
    """Convert a string date to a datetime object in UTC timezone if date is not None."""
    if date is None:
        return None
    return datetime.datetime.strptime(date, format).replace(tzinfo=datetime.UTC)
