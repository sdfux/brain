import pytz

from datetime import datetime, timedelta
from decouple import config

#TIMEZONE = config("TIMEZONE", default="America/Panama")
TIMEZONE = config("TIMEZONE", default="UTC")

class TimeTools():
    @staticmethod
    def get_hours_ago(now:datetime, hours:int) -> datetime:
        """
        Calculate hours back to from now
        """
        result = now - timedelta(hours=hours)
        return result

    @staticmethod
    def get_an_hour_ago() -> datetime:
        """
        Returns hour and an hour ago
        """
        cst = pytz.timezone(TIMEZONE)
        now = datetime.now(cst)
        result = now - timedelta(hours=1)
        return result

    @staticmethod
    def get_lowest_hour(time: datetime) -> datetime:
        """
        Truncates the hour to the lowest hour
        """
        result = datetime.combine(time.date(), datetime.min.time()) + timedelta(hours=time.hour // 1 * 1)
        return result

    @staticmethod
    def get_now()->datetime:
        """
        Returns now with timezone
        """
        cst = pytz.timezone(TIMEZONE)
        now = datetime.now(cst)
        return now