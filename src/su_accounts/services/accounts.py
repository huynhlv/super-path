from guardian.shortcuts import assign_perm

from su_accounts.constants.permissions import CHANGE_ACCOUNT, VIEW_ACCOUNT
from su_accounts.models import MemberAccount
from su_accounts.repositories import accounts


def grant_owner_access(account: MemberAccount) -> None:
    assign_perm(VIEW_ACCOUNT, account.user, account)
    assign_perm(CHANGE_ACCOUNT, account.user, account)


def get_account_totals(account: MemberAccount) -> dict[str, int]:
    """Totals for the account's current statement period, which the balances
    also describe. Imports add transactions for other periods."""
    return accounts.sum_current_period(account)
