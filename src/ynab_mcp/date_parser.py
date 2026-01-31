"""Natural language date expression parser for YNAB transaction searches."""

from datetime import datetime, timedelta
from typing import Optional, Tuple
import re
from dateutil.relativedelta import relativedelta


class DateRange:
    """Represents a date range with start and end dates."""

    def __init__(self, start: datetime, end: datetime):
        self.start = start
        self.end = end

    def to_ynab_format(self) -> Tuple[str, str]:
        """Convert to YNAB API date format (YYYY-MM-DD)."""
        return (
            self.start.strftime("%Y-%m-%d"),
            self.end.strftime("%Y-%m-%d")
        )


class DateParser:
    """Parse natural language date expressions into DateRange objects."""

    @staticmethod
    def parse(expression: str) -> Optional[DateRange]:
        """
        Parse a natural language date expression.

        Supported expressions:
        - "last month" - Previous calendar month
        - "this month" - Current month-to-date
        - "last quarter" - Previous Q1/Q2/Q3/Q4
        - "this quarter" - Current quarter-to-date
        - "year-to-date" or "ytd" - Jan 1 to today
        - "last N days" - N days ago to today
        - "Q1 2024", "Q2 2025", etc. - Specific quarter
        - "January 2024", "Feb 2025", etc. - Specific month
        - "January-March 2025" - Month range
        - "2024" - Entire year

        Args:
            expression: Natural language date expression

        Returns:
            DateRange object or None if expression couldn't be parsed
        """
        if not expression:
            return None

        expression = expression.strip().lower()
        today = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)

        # Last month
        if expression == "last month":
            first_of_this_month = today.replace(day=1)
            last_month_end = first_of_this_month - timedelta(days=1)
            last_month_start = last_month_end.replace(day=1)
            return DateRange(last_month_start, last_month_end)

        # This month
        if expression == "this month":
            month_start = today.replace(day=1)
            return DateRange(month_start, today)

        # Last quarter
        if expression == "last quarter":
            current_quarter = (today.month - 1) // 3
            if current_quarter == 0:
                # Q4 of last year
                year = today.year - 1
                quarter_start = datetime(year, 10, 1)
                quarter_end = datetime(year, 12, 31)
            else:
                # Previous quarter this year
                quarter_num = current_quarter
                quarter_start = datetime(today.year, (quarter_num - 1) * 3 + 1, 1)
                quarter_end = datetime(today.year, quarter_num * 3 + 1, 1) - timedelta(days=1)
            return DateRange(quarter_start, quarter_end)

        # This quarter
        if expression == "this quarter":
            current_quarter = (today.month - 1) // 3
            quarter_start = datetime(today.year, current_quarter * 3 + 1, 1)
            return DateRange(quarter_start, today)

        # Year-to-date
        if expression in ["year-to-date", "ytd"]:
            year_start = datetime(today.year, 1, 1)
            return DateRange(year_start, today)

        # Last N days
        last_days_match = re.match(r"last (\d+) days?", expression)
        if last_days_match:
            days = int(last_days_match.group(1))
            start_date = today - timedelta(days=days)
            return DateRange(start_date, today)

        # Quarter with year (e.g., "Q1 2024")
        quarter_match = re.match(r"q([1-4])\s+(\d{4})", expression)
        if quarter_match:
            quarter = int(quarter_match.group(1))
            year = int(quarter_match.group(2))
            quarter_start = datetime(year, (quarter - 1) * 3 + 1, 1)
            if quarter == 4:
                quarter_end = datetime(year, 12, 31)
            else:
                quarter_end = datetime(year, quarter * 3 + 1, 1) - timedelta(days=1)
            return DateRange(quarter_start, quarter_end)

        # Specific month (e.g., "January 2024", "Feb 2025")
        month_names = {
            "january": 1, "jan": 1,
            "february": 2, "feb": 2,
            "march": 3, "mar": 3,
            "april": 4, "apr": 4,
            "may": 5,
            "june": 6, "jun": 6,
            "july": 7, "jul": 7,
            "august": 8, "aug": 8,
            "september": 9, "sep": 9, "sept": 9,
            "october": 10, "oct": 10,
            "november": 11, "nov": 11,
            "december": 12, "dec": 12
        }

        single_month_match = re.match(r"(january|february|march|april|may|june|july|august|september|october|november|december|jan|feb|mar|apr|jun|jul|aug|sep|sept|oct|nov|dec)\s+(\d{4})", expression)
        if single_month_match:
            month_name = single_month_match.group(1)
            year = int(single_month_match.group(2))
            month = month_names[month_name]
            month_start = datetime(year, month, 1)
            # Last day of month
            if month == 12:
                month_end = datetime(year, 12, 31)
            else:
                month_end = datetime(year, month + 1, 1) - timedelta(days=1)
            return DateRange(month_start, month_end)

        # Month range (e.g., "January-March 2025")
        month_range_match = re.match(
            r"(january|february|march|april|may|june|july|august|september|october|november|december|jan|feb|mar|apr|jun|jul|aug|sep|sept|oct|nov|dec)\s*-\s*(january|february|march|april|may|june|july|august|september|october|november|december|jan|feb|mar|apr|jun|jul|aug|sep|sept|oct|nov|dec)\s+(\d{4})",
            expression
        )
        if month_range_match:
            start_month_name = month_range_match.group(1)
            end_month_name = month_range_match.group(2)
            year = int(month_range_match.group(3))
            start_month = month_names[start_month_name]
            end_month = month_names[end_month_name]

            range_start = datetime(year, start_month, 1)
            # Last day of end month
            if end_month == 12:
                range_end = datetime(year, 12, 31)
            else:
                range_end = datetime(year, end_month + 1, 1) - timedelta(days=1)
            return DateRange(range_start, range_end)

        # Entire year (e.g., "2024")
        year_match = re.match(r"(\d{4})$", expression)
        if year_match:
            year = int(year_match.group(1))
            year_start = datetime(year, 1, 1)
            year_end = datetime(year, 12, 31)
            return DateRange(year_start, year_end)

        # Couldn't parse
        return None
