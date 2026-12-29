from django.contrib.auth.models import User
from django.core.exceptions import PermissionDenied
from guardian.shortcuts import assign_perm

from su_accounts.constants.permissions import CHANGE_ACCOUNT, VIEW_ACCOUNT
from su_accounts.models import MemberAccount
from su_accounts.repositories import accounts


def grant_owner_access(account: MemberAccount) -> None:
    assign_perm(VIEW_ACCOUNT, account.user, account)
    assign_perm(CHANGE_ACCOUNT, account.user, account)


def get_member_account(user: User, permission: str = VIEW_ACCOUNT) -> MemberAccount | None:
    """The user's own account, or None. Owning it is not enough: the ACL must
    allow it too, so access can be withdrawn without deleting the account."""
    account = accounts.find_by_user(user)
    if account is not None and not user.has_perm(permission, account):
        raise PermissionDenied
    return account


def get_account_totals(account: MemberAccount) -> dict[str, int]:
    """Totals for the account's current statement period, which the balances
    also describe. Imports add transactions for other periods."""
    return accounts.sum_current_period(account)
