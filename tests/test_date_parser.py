"""Unit tests for date parser module."""

import pytest
from datetime import datetime
from ynab_mcp.date_parser import DateParser, DateRange


class TestDateRange:
    """Test DateRange class."""

    def test_to_ynab_format(self):
        """Test conversion to YNAB date format."""
        start = datetime(2024, 1, 15)
        end = datetime(2024, 1, 31)
        date_range = DateRange(start, end)

        start_str, end_str = date_range.to_ynab_format()
        assert start_str == "2024-01-15"
        assert end_str == "2024-01-31"


class TestDateParser:
    """Test DateParser class."""

    def test_last_month(self):
        """Test 'last month' expression."""
        result = DateParser.parse("last month")
        assert result is not None
        start, end = result.to_ynab_format()

        # Should be previous calendar month
        now = datetime.now()
        if now.month == 1:
            # January - should be December of last year
            assert start.startswith(f"{now.year - 1}-12-01")
            assert end.startswith(f"{now.year - 1}-12-31")
        else:
            # Other months
            prev_month = now.month - 1
            assert start.startswith(f"{now.year}-{prev_month:02d}-01")

    def test_this_month(self):
        """Test 'this month' expression."""
        result = DateParser.parse("this month")
        assert result is not None
        start, end = result.to_ynab_format()

        now = datetime.now()
        assert start == f"{now.year}-{now.month:02d}-01"

    def test_year_to_date(self):
        """Test 'year-to-date' and 'ytd' expressions."""
        for expression in ["year-to-date", "ytd"]:
            result = DateParser.parse(expression)
            assert result is not None
            start, end = result.to_ynab_format()

            now = datetime.now()
            assert start == f"{now.year}-01-01"
            assert end == now.strftime("%Y-%m-%d")

    def test_last_n_days(self):
        """Test 'last N days' expression."""
        result = DateParser.parse("last 30 days")
        assert result is not None
        start, end = result.to_ynab_format()

        now = datetime.now()
        assert end == now.strftime("%Y-%m-%d")
        # Start should be 30 days ago (approximate check)
        assert start < end

        # Test singular
        result = DateParser.parse("last 1 day")
        assert result is not None

    def test_quarter_with_year(self):
        """Test 'Q1 2024' style expressions."""
        result = DateParser.parse("Q1 2024")
        assert result is not None
        start, end = result.to_ynab_format()
        assert start == "2024-01-01"
        assert end == "2024-03-31"

        result = DateParser.parse("Q2 2024")
        assert result is not None
        start, end = result.to_ynab_format()
        assert start == "2024-04-01"
        assert end == "2024-06-30"

        result = DateParser.parse("Q3 2024")
        assert result is not None
        start, end = result.to_ynab_format()
        assert start == "2024-07-01"
        assert end == "2024-09-30"

        result = DateParser.parse("Q4 2024")
        assert result is not None
        start, end = result.to_ynab_format()
        assert start == "2024-10-01"
        assert end == "2024-12-31"

    def test_specific_month(self):
        """Test specific month expressions."""
        result = DateParser.parse("January 2024")
        assert result is not None
        start, end = result.to_ynab_format()
        assert start == "2024-01-01"
        assert end == "2024-01-31"

        # Test abbreviated month
        result = DateParser.parse("Feb 2024")
        assert result is not None
        start, end = result.to_ynab_format()
        assert start == "2024-02-01"
        assert end == "2024-02-29"  # 2024 is a leap year

        # Test December (edge case)
        result = DateParser.parse("December 2023")
        assert result is not None
        start, end = result.to_ynab_format()
        assert start == "2023-12-01"
        assert end == "2023-12-31"

    def test_month_range(self):
        """Test month range expressions."""
        result = DateParser.parse("January-March 2025")
        assert result is not None
        start, end = result.to_ynab_format()
        assert start == "2025-01-01"
        assert end == "2025-03-31"

        # Test abbreviated
        result = DateParser.parse("Jan-Mar 2025")
        assert result is not None
        start, end = result.to_ynab_format()
        assert start == "2025-01-01"
        assert end == "2025-03-31"

    def test_entire_year(self):
        """Test entire year expression."""
        result = DateParser.parse("2024")
        assert result is not None
        start, end = result.to_ynab_format()
        assert start == "2024-01-01"
        assert end == "2024-12-31"

    def test_this_quarter(self):
        """Test 'this quarter' expression."""
        result = DateParser.parse("this quarter")
        assert result is not None
        start, end = result.to_ynab_format()

        now = datetime.now()
        current_quarter = (now.month - 1) // 3
        expected_start_month = current_quarter * 3 + 1
        assert start == f"{now.year}-{expected_start_month:02d}-01"

    def test_last_quarter(self):
        """Test 'last quarter' expression."""
        result = DateParser.parse("last quarter")
        assert result is not None
        # Just verify it parses without error
        start, end = result.to_ynab_format()
        assert start < end

    def test_invalid_expression(self):
        """Test invalid expressions return None."""
        assert DateParser.parse("invalid date") is None
        assert DateParser.parse("Q5 2024") is None
        assert DateParser.parse("") is None
        assert DateParser.parse(None) is None

    def test_case_insensitive(self):
        """Test that parsing is case-insensitive."""
        result1 = DateParser.parse("LAST MONTH")
        result2 = DateParser.parse("last month")
        assert result1 is not None
        assert result2 is not None
        assert result1.to_ynab_format() == result2.to_ynab_format()
