"""Who may use the member endpoints. List these after `IsAuthenticated`, so that
a missing sign-in is reported as 401.

They look up the user's own account, check the ACL on it, and leave it on the
request as `member_account` for the view to pass to its service.
"""
from typing import cast

from django.utils.translation import gettext as _
from rest_framework.exceptions import NotFound
from rest_framework.permissions import SAFE_METHODS, BasePermission
from rest_framework.request import Request
from rest_framework.views import APIView

from .constants.permissions import CHANGE_ACCOUNT, VIEW_ACCOUNT
from .repositories import accounts
from .requests import MemberRequest


class CanViewAccount(BasePermission):
    """Owning the account is not enough: the ACL must allow it too, so access
    can be withdrawn without deleting the account."""

    def get_required_permission(self, request: Request) -> str:
        return VIEW_ACCOUNT

    def has_permission(self, request: Request, view: APIView) -> bool:
        member_request = cast(MemberRequest, request)
        account = accounts.find_by_user(member_request.user)
        if account is None:
            raise NotFound(_('No member account is available.'))
        if not member_request.user.has_perm(self.get_required_permission(request), account):
            return False
        member_request.member_account = account
        return True


class CanViewOrChangeAccount(CanViewAccount):
    """Reading needs the view permission, every other method the change one."""

    def get_required_permission(self, request: Request) -> str:
        return VIEW_ACCOUNT if request.method in SAFE_METHODS else CHANGE_ACCOUNT
