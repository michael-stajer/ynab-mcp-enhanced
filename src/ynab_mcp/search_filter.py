"""Client-side filtering for YNAB transactions."""

from datetime import datetime
from typing import List, Dict, Any, Optional


class TransactionFilter:
    """Filter transactions by text, amount, and date range."""

    @staticmethod
    def search_text(
        transactions: List[Dict[str, Any]],
        query: str,
        fields: Optional[List[str]] = None,
        case_sensitive: bool = False,
        match_all_terms: bool = True
    ) -> List[Dict[str, Any]]:
        """
        Filter transactions by text search.

        Args:
            transactions: List of transaction dictionaries
            query: Search query string
            fields: Fields to search in (default: payee_name, memo, import_payee_name, category_name)
            case_sensitive: Whether to match case
            match_all_terms: If True, all terms must match (AND logic); if False, any term matches (OR logic)

        Returns:
            Filtered list of transactions
        """
        if not query:
            return transactions

        if fields is None:
            fields = ["payee_name", "memo", "import_payee_name", "category_name"]

        # Split query into terms
        terms = query.split()
        if not case_sensitive:
            terms = [term.lower() for term in terms]

        results = []
        for transaction in transactions:
            # Collect searchable text from specified fields
            searchable_text = []
            for field in fields:
                value = transaction.get(field)
                if value:
                    searchable_text.append(value if case_sensitive else value.lower())

            combined_text = " ".join(searchable_text)

            # Check if terms match
            if match_all_terms:
                # AND logic - all terms must match
                if all(term in combined_text for term in terms):
                    results.append(transaction)
            else:
                # OR logic - any term matches
                if any(term in combined_text for term in terms):
                    results.append(transaction)

        return results

    @staticmethod
    def search_amount(
        transactions: List[Dict[str, Any]],
        min_amount: Optional[int] = None,
        max_amount: Optional[int] = None
    ) -> List[Dict[str, Any]]:
        """
        Filter transactions by amount range.

        Args:
            transactions: List of transaction dictionaries
            min_amount: Minimum amount in milliunits (negative for outflows)
            max_amount: Maximum amount in milliunits (negative for outflows)

        Returns:
            Filtered list of transactions

        Note:
            YNAB amounts are in milliunits (1000 = $1.00).
            Outflows are negative, inflows are positive.
        """
        if min_amount is None and max_amount is None:
            return transactions

        results = []
        for transaction in transactions:
            amount = transaction.get("amount", 0)

            # Check min amount
            if min_amount is not None and amount < min_amount:
                continue

            # Check max amount
            if max_amount is not None and amount > max_amount:
                continue

            results.append(transaction)

        return results

    @staticmethod
    def filter_by_date_range(
        transactions: List[Dict[str, Any]],
        start_date: Optional[str] = None,
        end_date: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Filter transactions by date range.

        Args:
            transactions: List of transaction dictionaries
            start_date: Start date in YYYY-MM-DD format (inclusive)
            end_date: End date in YYYY-MM-DD format (inclusive)

        Returns:
            Filtered list of transactions
        """
        if start_date is None and end_date is None:
            return transactions

        # Convert date strings to datetime for comparison
        start_dt = datetime.strptime(start_date, "%Y-%m-%d") if start_date else None
        end_dt = datetime.strptime(end_date, "%Y-%m-%d") if end_date else None

        results = []
        for transaction in transactions:
            transaction_date_str = transaction.get("date")
            if not transaction_date_str:
                continue

            transaction_dt = datetime.strptime(transaction_date_str, "%Y-%m-%d")

            # Check date range
            if start_dt and transaction_dt < start_dt:
                continue
            if end_dt and transaction_dt > end_dt:
                continue

            results.append(transaction)

        return results

    @staticmethod
    def apply_filters(
        transactions: List[Dict[str, Any]],
        text_query: Optional[str] = None,
        search_fields: Optional[List[str]] = None,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        min_amount: Optional[int] = None,
        max_amount: Optional[int] = None,
        limit: Optional[int] = None
    ) -> List[Dict[str, Any]]:
        """
        Apply multiple filters to transactions in sequence.

        Args:
            transactions: List of transaction dictionaries
            text_query: Text search query
            search_fields: Fields to search in
            start_date: Start date in YYYY-MM-DD format
            end_date: End date in YYYY-MM-DD format
            min_amount: Minimum amount in milliunits
            max_amount: Maximum amount in milliunits
            limit: Maximum number of results to return

        Returns:
            Filtered list of transactions
        """
        results = transactions

        # Apply date filter
        if start_date or end_date:
            results = TransactionFilter.filter_by_date_range(results, start_date, end_date)

        # Apply text search
        if text_query:
            results = TransactionFilter.search_text(results, text_query, fields=search_fields)

        # Apply amount filter
        if min_amount is not None or max_amount is not None:
            results = TransactionFilter.search_amount(results, min_amount, max_amount)

        # Apply limit
        if limit is not None and limit > 0:
            results = results[:limit]

        return results
