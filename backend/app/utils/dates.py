from datetime import date, datetime
from zoneinfo import ZoneInfo

IST = ZoneInfo("Asia/Kolkata")


def today_ist() -> date:
    """Current date in Asia/Kolkata — used for renewal/reminder logic."""
    return datetime.now(IST).date()
