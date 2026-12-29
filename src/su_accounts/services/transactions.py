from django.contrib.auth.models import User
from django.db.models import QuerySet

from su_accounts.models import Transaction
from su_accounts.repositories import transactions
from su_accounts.validations.transaction_filters import read_transaction_filters

from .accounts import get_member_account


def get_member_transactions(
    user: User,
    *,
    category: str | None = None,
    start: str | None = None,
    end: str | None = None,
) -> QuerySet[Transaction] | None:
    account = get_member_account(user)
    if account is None:
        return None
    filters = read_transaction_filters(category=category, start=start, end=end)
    return transactions.list_transactions(account, filters)
