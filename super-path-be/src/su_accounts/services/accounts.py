from django.contrib.auth.models import User
from guardian.shortcuts import assign_perm

from su_accounts.constants.permissions import CHANGE_ACCOUNT, VIEW_ACCOUNT
from su_accounts.models import MemberAccount
from su_accounts.repositories import accounts


def grant_owner_access(account: MemberAccount) -> None:
    assign_perm(VIEW_ACCOUNT, account.user, account)
    assign_perm(CHANGE_ACCOUNT, account.user, account)


def open_account(user: User) -> MemberAccount:
    """An empty account, which the member fills by importing statements. The
    owner's access is granted by a signal."""
    return accounts.create_empty(user)


def get_account_totals(account: MemberAccount) -> dict[str, int]:
    """Totals for the account's current statement period, which the balances
    also describe. Imports add transactions for other periods."""
    return accounts.sum_current_period(account)
