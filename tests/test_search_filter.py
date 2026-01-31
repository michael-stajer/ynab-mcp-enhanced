"""Unit tests for search filter module."""

import pytest
from ynab_mcp.search_filter import TransactionFilter


class TestTransactionFilter:
    """Test TransactionFilter class."""

    @pytest.fixture
    def sample_transactions(self):
        """Sample transaction data for testing."""
        return [
            {
                "id": "1",
                "date": "2024-01-15",
                "amount": -50000,  # -$50.00
                "payee_name": "Amazon",
                "memo": "Books",
                "category_name": "Shopping"
            },
            {
                "id": "2",
                "date": "2024-01-20",
                "amount": -25000,  # -$25.00
                "payee_name": "Starbucks",
                "memo": "Coffee",
                "category_name": "Food & Dining"
            },
            {
                "id": "3",
                "date": "2024-02-05",
                "amount": -100000,  # -$100.00
                "payee_name": "Amazon",
                "memo": "Electronics",
                "category_name": "Shopping"
            },
            {
                "id": "4",
                "date": "2024-02-10",
                "amount": 500000,  # +$500.00 (income)
                "payee_name": "Employer",
                "memo": "Salary",
                "category_name": "Income"
            },
            {
                "id": "5",
                "date": "2024-02-15",
                "amount": -15000,  # -$15.00
                "payee_name": "Whole Foods",
                "memo": "Groceries",
                "category_name": "Food & Dining"
            },
        ]

    def test_search_text_single_term(self, sample_transactions):
        """Test text search with single term."""
        results = TransactionFilter.search_text(sample_transactions, "Amazon")
        assert len(results) == 2
        assert all(t["payee_name"] == "Amazon" for t in results)

    def test_search_text_multiple_terms_and_logic(self, sample_transactions):
        """Test text search with multiple terms (AND logic)."""
        results = TransactionFilter.search_text(
            sample_transactions, "Amazon Electronics", match_all_terms=True
        )
        assert len(results) == 1
        assert results[0]["id"] == "3"

    def test_search_text_multiple_terms_or_logic(self, sample_transactions):
        """Test text search with multiple terms (OR logic)."""
        results = TransactionFilter.search_text(
            sample_transactions, "Amazon Starbucks", match_all_terms=False
        )
        assert len(results) == 3

    def test_search_text_case_insensitive(self, sample_transactions):
        """Test case-insensitive search."""
        results = TransactionFilter.search_text(sample_transactions, "amazon")
        assert len(results) == 2

    def test_search_text_in_memo(self, sample_transactions):
        """Test searching in memo field."""
        results = TransactionFilter.search_text(sample_transactions, "Coffee")
        assert len(results) == 1
        assert results[0]["id"] == "2"

    def test_search_text_custom_fields(self, sample_transactions):
        """Test searching in custom fields."""
        results = TransactionFilter.search_text(
            sample_transactions, "Coffee", fields=["payee_name"]
        )
        # Should not find anything (Coffee is in memo, not payee_name)
        assert len(results) == 0

        results = TransactionFilter.search_text(
            sample_transactions, "Coffee", fields=["memo"]
        )
        assert len(results) == 1

    def test_search_text_empty_query(self, sample_transactions):
        """Test empty query returns all transactions."""
        results = TransactionFilter.search_text(sample_transactions, "")
        assert len(results) == len(sample_transactions)

    def test_search_amount_max(self, sample_transactions):
        """Test amount search with max filter."""
        results = TransactionFilter.search_amount(
            sample_transactions, max_amount=-30000
        )
        # Should find transactions <= -$30
        assert len(results) == 2
        assert all(t["amount"] <= -30000 for t in results)

    def test_search_amount_min(self, sample_transactions):
        """Test amount search with min filter."""
        results = TransactionFilter.search_amount(
            sample_transactions, min_amount=-50000
        )
        # Should find transactions >= -$50
        assert len(results) == 4

    def test_search_amount_range(self, sample_transactions):
        """Test amount search with min and max."""
        results = TransactionFilter.search_amount(
            sample_transactions, min_amount=-60000, max_amount=-20000
        )
        # Should find transactions between -$60 and -$20
        assert len(results) == 2

    def test_search_amount_no_filters(self, sample_transactions):
        """Test amount search with no filters returns all."""
        results = TransactionFilter.search_amount(sample_transactions)
        assert len(results) == len(sample_transactions)

    def test_filter_by_date_range(self, sample_transactions):
        """Test date range filtering."""
        results = TransactionFilter.filter_by_date_range(
            sample_transactions, start_date="2024-01-01", end_date="2024-01-31"
        )
        # Should find all January transactions
        assert len(results) == 2
        assert all(t["date"].startswith("2024-01") for t in results)

    def test_filter_by_date_start_only(self, sample_transactions):
        """Test date filtering with start date only."""
        results = TransactionFilter.filter_by_date_range(
            sample_transactions, start_date="2024-02-01"
        )
        # Should find all February transactions
        assert len(results) == 3

    def test_filter_by_date_end_only(self, sample_transactions):
        """Test date filtering with end date only."""
        results = TransactionFilter.filter_by_date_range(
            sample_transactions, end_date="2024-01-31"
        )
        # Should find all January transactions
        assert len(results) == 2

    def test_filter_by_date_no_filters(self, sample_transactions):
        """Test date filtering with no filters returns all."""
        results = TransactionFilter.filter_by_date_range(sample_transactions)
        assert len(results) == len(sample_transactions)

    def test_apply_filters_combined(self, sample_transactions):
        """Test applying multiple filters together."""
        results = TransactionFilter.apply_filters(
            sample_transactions,
            text_query="Amazon",
            start_date="2024-02-01",
            max_amount=-50000
        )
        # Should find Amazon transaction in February with amount <= -$50
        assert len(results) == 1
        assert results[0]["id"] == "3"

    def test_apply_filters_with_limit(self, sample_transactions):
        """Test applying filters with limit."""
        results = TransactionFilter.apply_filters(
            sample_transactions, limit=2
        )
        assert len(results) == 2

    def test_apply_filters_no_filters(self, sample_transactions):
        """Test applying no filters returns all."""
        results = TransactionFilter.apply_filters(sample_transactions)
        assert len(results) == len(sample_transactions)

    def test_search_text_with_missing_fields(self):
        """Test search with transactions missing fields."""
        transactions = [
            {"id": "1", "payee_name": "Amazon"},
            {"id": "2", "memo": "Coffee"},  # No payee_name
            {"id": "3"},  # No searchable fields
        ]

        results = TransactionFilter.search_text(transactions, "Amazon")
        assert len(results) == 1

        results = TransactionFilter.search_text(transactions, "Coffee")
        assert len(results) == 1

    def test_filter_by_date_missing_date_field(self):
        """Test date filtering with missing date fields."""
        transactions = [
            {"id": "1", "date": "2024-01-15"},
            {"id": "2"},  # No date field
        ]

        results = TransactionFilter.filter_by_date_range(
            transactions, start_date="2024-01-01", end_date="2024-01-31"
        )
        # Should only include transaction with date
        assert len(results) == 1
        assert results[0]["id"] == "1"
