from collections.abc import Mapping
from datetime import date
from typing import Any

from su_accounts.models import MemberAccount, Statement


def create_statement(account: MemberAccount, values: Mapping[str, Any]) -> Statement:
    statement = Statement.objects.create(account=account, **values)
    # Read the dates back as dates rather than text.
    statement.refresh_from_db()
    return statement


def period_is_taken(account: MemberAccount, start: date, end: date) -> bool:
    """Whether the account already has data for any part of the period."""
    current = account.statement_period
    return (
        (current is not None and current[0] <= end and current[1] >= start)
        or account.statements.overlapping(start, end).exists()
        or account.transactions.in_period(start, end).exists()
    )
