from django.contrib.auth.models import User
from django.db.models import Q, Sum

from su_accounts.constants.transactions import TOTAL_CATEGORIES
from su_accounts.models import MemberAccount, Statement


def find_by_user(user: User) -> MemberAccount | None:
    return MemberAccount.objects.owned_by(user).first()


def exists_for_user(user: User) -> bool:
    return MemberAccount.objects.owned_by(user).exists()


def create_empty(user: User) -> MemberAccount:
    return MemberAccount.objects.create(user=user)


def lock_account(pk: int) -> MemberAccount:
    """Call inside a transaction, which holds the lock until it ends."""
    return MemberAccount.objects.select_for_update().get(pk=pk)


def sum_current_period(account: MemberAccount) -> dict[str, int]:
    period = account.statement_period
    if period is None:
        return dict.fromkeys(TOTAL_CATEGORIES, 0)
    aggregates = {
        field: Sum('amount_cents', filter=Q(category=category))
        for field, category in TOTAL_CATEGORIES.items()
    }
    totals = account.transactions.in_period(*period).aggregate(**aggregates)
    return {field: totals[field] or 0 for field in TOTAL_CATEGORIES}


def show_statement(account: MemberAccount, statement: Statement) -> None:
    """Make a statement the account's current one."""
    account.fund_name = statement.fund_name
    account.statement_period_start = statement.period_start
    account.statement_period_end = statement.period_end
    account.opening_balance_cents = statement.opening_balance_cents
    account.closing_balance_cents = statement.closing_balance_cents
    account.save()
