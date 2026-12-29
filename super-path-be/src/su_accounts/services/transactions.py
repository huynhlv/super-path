from django.db.models import QuerySet

from su_accounts.models import MemberAccount, Transaction
from su_accounts.repositories import transactions
from su_accounts.validations.transaction_filters import read_transaction_filters


def get_member_transactions(
    account: MemberAccount,
    *,
    category: str | None = None,
    start: str | None = None,
    end: str | None = None,
) -> QuerySet[Transaction]:
    filters = read_transaction_filters(category=category, start=start, end=end)
    return transactions.list_transactions(account, filters)
