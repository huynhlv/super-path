from django.contrib.auth.models import User
from django.core.exceptions import PermissionDenied
from django.db.models import Q, QuerySet, Sum
from django.utils.dateparse import parse_date
from django.utils.translation import gettext as _
from guardian.shortcuts import assign_perm

from .models import MemberAccount, Transaction

VIEW_ACCOUNT = 'accounts.view_memberaccount'
CHANGE_ACCOUNT = 'accounts.change_memberaccount'

TOTAL_CATEGORIES = {
    'employer_contributions_cents': Transaction.Category.EMPLOYER_CONTRIBUTION,
    'employee_contributions_cents': Transaction.Category.EMPLOYEE_CONTRIBUTION,
    'investment_earnings_cents': Transaction.Category.INVESTMENT_EARNING,
    'fees_cents': Transaction.Category.FEE,
    'insurance_cents': Transaction.Category.INSURANCE,
}


class InvalidTransactionFilter(ValueError):
    pass


def grant_owner_access(account: MemberAccount) -> None:
    assign_perm(VIEW_ACCOUNT, account.user, account)
    assign_perm(CHANGE_ACCOUNT, account.user, account)


def get_member_account(user: User, permission: str = VIEW_ACCOUNT) -> MemberAccount | None:
    """The user's own account, or None. Owning it is not enough: the ACL must
    allow it too, so access can be withdrawn without deleting the account."""
    account = MemberAccount.objects.filter(user=user).first()
    if account is not None and not user.has_perm(permission, account):
        raise PermissionDenied
    return account


def get_account_totals(account: MemberAccount) -> dict[str, int]:
    """Totals for the account's current statement period, which the balances
    also describe. Imports add transactions for other periods."""
    aggregates = {
        field: Sum('amount_cents', filter=Q(category=category))
        for field, category in TOTAL_CATEGORIES.items()
    }
    totals = account.transactions.filter(
        date__range=(account.statement_period_start, account.statement_period_end),
    ).aggregate(**aggregates)
    return {field: totals[field] or 0 for field in TOTAL_CATEGORIES}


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

    transactions = account.transactions.all()

    if category:
        valid_categories = {choice[0] for choice in Transaction.Category.choices}
        if category not in valid_categories:
            raise InvalidTransactionFilter(_('Invalid category.'))
        transactions = transactions.filter(category=category)

    if start:
        parsed_start = parse_date(start)
        if parsed_start is None:
            raise InvalidTransactionFilter(_('Invalid start date.'))
        transactions = transactions.filter(date__gte=parsed_start)

    if end:
        parsed_end = parse_date(end)
        if parsed_end is None:
            raise InvalidTransactionFilter(_('Invalid end date.'))
        transactions = transactions.filter(date__lte=parsed_end)

    return transactions
