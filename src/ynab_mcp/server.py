"""
YNAB MCP Server - Main entry point
"""

from typing import Any, Dict, List, Optional

from fastmcp import Context, FastMCP

from ynab_mcp.config import config
from ynab_mcp.ynab import YNABClient
from ynab_mcp.date_parser import DateParser
from ynab_mcp.search_filter import TransactionFilter

ynab = YNABClient()
mcp = FastMCP(name="ynab")


@mcp.tool()
async def get_budgets(ctx: Context) -> Dict[str, Any]:
    """
    Retrieve all budgets for the authenticated user.

    Returns:
        Dictionary with budget data (all amounts in milliunits)
    """
    ctx.info("Retrieving budgets...")
    return await ynab.get_budgets()


@mcp.tool()
async def get_accounts(ctx: Context, budget_id: str):
    """
    Retrieve all accounts for a specific budget.

    Args:
        budget_id: The budget ID to fetch accounts for

    Returns:
        Dictionary with account data (all amounts in milliunits)
    """
    ctx.info(f"Retrieving accounts for budget {budget_id}...")
    return await ynab.get_accounts(budget_id)


@mcp.tool()
async def get_categories(ctx: Context, budget_id: str) -> Dict[str, Any]:
    """
    Retrieve all categories for a specific budget.

    Args:
        budget_id: The budget ID to fetch categories for

    Returns:
        Dictionary with category data (all amounts in milliunits)
    """
    ctx.info(f"Retrieving categories for budget {budget_id}...")
    return await ynab.get_categories(budget_id)


@mcp.tool()
async def get_transactions(
    ctx: Context,
    budget_id: str,
    since_date: Optional[str] = None,
    account_id: Optional[str] = None,
    category_id: Optional[str] = None,
    limit: int = 20,
) -> Dict[str, List[Dict[str, Any]]]:
    """
    Retrieve transactions for a specific budget, optionally filtered by date,
    account, or category.

    Args:
        budget_id: The budget ID to fetch transactions for
        since_date: Optional date filter in YYYY-MM-DD format
        account_id: Optional account ID filter
        category_id: Optional category ID filter
        limit: Maximum number of transactions to return (default: 20)

    Returns:
        Dictionary with transaction data (all amounts in milliunits)
    """
    ctx.info(f"Retrieving transactions for budget {budget_id}...")

    filters = []
    if since_date:
        filters.append(f"since {since_date}")
    if account_id:
        filters.append(f"for account {account_id}")
    if category_id:
        filters.append(f"in category {category_id}")
    if filters:
        ctx.info(f"Applying filters: {', '.join(filters)}")

    return await ynab.get_transactions(
        budget_id, since_date, account_id, category_id, limit
    )


@mcp.tool()
async def create_transaction(
    ctx: Context,
    budget_id: str,
    account_id: str,
    date: str,
    amount: int,
    payee_name: str,
    category_id: Optional[str] = None,
    memo: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Create a new transaction in the specified budget.

    Args:
        budget_id: The budget ID
        account_id: The account ID
        date: Transaction date in YYYY-MM-DD format
        amount: Transaction amount in milliunits (1000 = $1.00, with negative for outflow and positive for inflow)
        payee_name: Name of the payee
        category_id: Optional category ID
        memo: Optional memo for the transaction

    Returns:
        Dictionary with success status and transaction info (amounts in milliunits)
    """
    ctx.info(f"Creating transaction of {amount} for {payee_name}...")

    return await ynab.create_transaction(
        budget_id, account_id, date, amount, payee_name, category_id, memo
    )


@mcp.tool()
async def create_category(
    ctx: Context, budget_id: str, group_id: str, name: str
) -> Dict[str, Any]:
    """
    Create a new category in the specified budget group.

    Args:
        budget_id: The budget ID
        group_id: The category group ID
        name: Name of the new category

    Returns:
        Dictionary with success status and category info
    """
    ctx.info(f"Creating category '{name}' in group {group_id}...")

    return await ynab.create_category(budget_id, group_id, name)


@mcp.tool()
async def update_category_budgeted(
    ctx: Context, budget_id: str, category_id: str, month: str, amount: int
) -> Dict[str, Any]:
    """
    Update the budgeted amount for a category in a specific month.

    Args:
        budget_id: The budget ID
        category_id: The category ID
        month: Month in YYYY-MM format
        amount: Budgeted amount to set in milliunits

    Returns:
        Dictionary with success status and updated category info (amounts in milliunits)
    """
    ctx.info(f"Updating budget for category {category_id} to {amount}...")
    return await ynab.update_category_budgeted(budget_id, category_id, month, amount)


@mcp.tool()
async def get_budget_summary(
    ctx: Context, budget_id: str, month: Optional[str] = None
) -> Dict[str, Any]:
    """
    Get a summary of the budget, optionally for a specific month.

    Args:
        budget_id: The budget ID
        month: Optional month in YYYY-MM format (defaults to current month)

    Returns:
        Dictionary with budget summary information (all amounts in milliunits)
    """
    if month:
        ctx.info(f"Retrieving budget summary for {month}...")
    else:
        ctx.info("Retrieving overall budget summary...")

    return await ynab.get_budget_summary(budget_id, month)


@mcp.tool()
async def update_transaction(
    ctx: Context,
    budget_id: str,
    transaction_id: str,
    account_id: Optional[str] = None,
    date: Optional[str] = None,
    amount: Optional[int] = None,
    payee_name: Optional[str] = None,
    category_id: Optional[str] = None,
    memo: Optional[str] = None,
    cleared: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Update an existing transaction in the specified budget.

    Args:
        budget_id: The budget ID
        transaction_id: The ID of the transaction to update
        account_id: Optional account ID to update
        date: Optional transaction date in YYYY-MM-DD format
        amount: Optional transaction amount (negative for outflow, positive for inflow)
        payee_name: Optional payee name to update
        category_id: Optional category ID to update
        memo: Optional memo to update
        cleared: Optional cleared status ('cleared', 'uncleared', or 'reconciled')

    Returns:
        Dictionary with updated transaction info (amounts in milliunits)
    """
    ctx.info(f"Updating transaction {transaction_id}...")

    fields_to_update = []
    if account_id:
        fields_to_update.append("account")
    if date:
        fields_to_update.append("date")
    if amount is not None:
        fields_to_update.append("amount")
    if payee_name:
        fields_to_update.append("payee")
    if category_id:
        fields_to_update.append("category")
    if memo is not None:
        fields_to_update.append("memo")
    if cleared:
        fields_to_update.append("cleared status")

    if fields_to_update:
        ctx.info(f"Updating fields: {', '.join(fields_to_update)}")

    return await ynab.update_transaction(
        budget_id,
        transaction_id,
        account_id,
        date,
        amount,
        payee_name,
        category_id,
        memo,
        cleared,
    )


@mcp.tool()
async def search_transactions(
    ctx: Context,
    budget_id: str,
    text_query: Optional[str] = None,
    date_expression: Optional[str] = None,
    since_date: Optional[str] = None,
    until_date: Optional[str] = None,
    account_id: Optional[str] = None,
    category_id: Optional[str] = None,
    min_amount: Optional[int] = None,
    max_amount: Optional[int] = None,
    search_fields: Optional[str] = None,
    limit: int = 100,
) -> Dict[str, Any]:
    """
    Search transactions with advanced filtering capabilities.

    Supports text search, natural language dates, and amount filtering.
    All filters are combined with AND logic.

    Args:
        budget_id: The budget ID to search transactions in
        text_query: Text to search for in payee names and memos (e.g., "Amazon")
        date_expression: Natural language date expression (e.g., "last month", "Q1 2024", "year-to-date")
        since_date: Optional start date in YYYY-MM-DD format (overrides date_expression)
        until_date: Optional end date in YYYY-MM-DD format (overrides date_expression)
        account_id: Optional account ID filter
        category_id: Optional category ID filter
        min_amount: Minimum amount in milliunits (negative for outflows, e.g., -100000 = -$100)
        max_amount: Maximum amount in milliunits (negative for outflows, e.g., -10000 = -$10)
        search_fields: Comma-separated list of fields to search (default: payee_name,memo,import_payee_name,category_name)
        limit: Maximum number of results to return (default: 100)

    Returns:
        Dictionary with filtered transactions and search metadata

    Examples:
        - Find Amazon purchases last month:
          search_transactions(budget_id="...", text_query="Amazon", date_expression="last month")

        - Find large expenses in Q1 2024:
          search_transactions(budget_id="...", date_expression="Q1 2024", max_amount=-100000)

        - Search for Starbucks year-to-date:
          search_transactions(budget_id="...", text_query="Starbucks", date_expression="ytd")

    Note:
        YNAB amounts are in milliunits (1000 = $1.00).
        Outflows are negative, inflows are positive.
    """
    ctx.info(f"Searching transactions in budget {budget_id}...")

    # Parse date expression if provided
    start_date = since_date
    end_date = until_date

    if date_expression and not (since_date and until_date):
        date_range = DateParser.parse(date_expression)
        if date_range:
            parsed_start, parsed_end = date_range.to_ynab_format()
            if not start_date:
                start_date = parsed_start
            if not end_date:
                end_date = parsed_end
            ctx.info(f"Parsed date expression '{date_expression}' to {start_date} - {end_date}")
        else:
            ctx.warning(f"Could not parse date expression: '{date_expression}'")

    # Build log message for filters
    filters = []
    if text_query:
        filters.append(f"text: '{text_query}'")
    if start_date and end_date:
        filters.append(f"dates: {start_date} to {end_date}")
    elif start_date:
        filters.append(f"since: {start_date}")
    elif end_date:
        filters.append(f"until: {end_date}")
    if account_id:
        filters.append(f"account: {account_id}")
    if category_id:
        filters.append(f"category: {category_id}")
    if min_amount is not None:
        filters.append(f"min amount: {min_amount}")
    if max_amount is not None:
        filters.append(f"max amount: {max_amount}")
    if filters:
        ctx.info(f"Filters: {', '.join(filters)}")

    # Fetch transactions from YNAB API
    # Use start_date as since_date to minimize data transfer
    api_since_date = start_date
    ctx.info(f"Fetching transactions from API (since_date={api_since_date})...")

    raw_response = await ynab.get_transactions(
        budget_id, api_since_date, account_id, category_id, limit=None  # Fetch all for filtering
    )

    # Extract transactions list
    transactions = raw_response.get("transactions", [])
    total_fetched = len(transactions)
    ctx.info(f"Fetched {total_fetched} transactions from API")

    # Parse search_fields if provided
    fields_list = None
    if search_fields:
        fields_list = [f.strip() for f in search_fields.split(",")]

    # Apply client-side filters
    filtered = TransactionFilter.apply_filters(
        transactions=transactions,
        text_query=text_query,
        search_fields=fields_list,
        start_date=start_date,
        end_date=end_date,
        min_amount=min_amount,
        max_amount=max_amount,
        limit=limit
    )

    result_count = len(filtered)
    ctx.info(f"Returning {result_count} transactions after filtering")

    return {
        "transactions": filtered,
        "metadata": {
            "total_fetched": total_fetched,
            "total_returned": result_count,
            "filters_applied": {
                "text_query": text_query,
                "date_expression": date_expression,
                "start_date": start_date,
                "end_date": end_date,
                "account_id": account_id,
                "category_id": category_id,
                "min_amount": min_amount,
                "max_amount": max_amount,
                "limit": limit
            }
        }
    }


def main():
    config.validate()
    mcp.run()


if __name__ == "__main__":
    main()
