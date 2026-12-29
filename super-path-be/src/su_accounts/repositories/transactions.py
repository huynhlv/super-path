from collections.abc import Iterable, Mapping
from typing import Any

from django.db.models import QuerySet

from su_accounts.entities.transaction_filters import TransactionFilters
from su_accounts.models import MemberAccount, Statement, Transaction


def list_transactions(account: MemberAccount, filters: TransactionFilters) -> QuerySet[Transaction]:
    transactions = account.transactions.all()
    if filters.category:
        transactions = transactions.filter(category=filters.category)
    if filters.start:
        transactions = transactions.filter(date__gte=filters.start)
    if filters.end:
        transactions = transactions.filter(date__lte=filters.end)
    return transactions


def add_transactions(statement: Statement, rows: Iterable[Mapping[str, Any]]) -> None:
    Transaction.objects.bulk_create([
        Transaction(account_id=statement.account_id, statement=statement, **row) for row in rows
    ])
