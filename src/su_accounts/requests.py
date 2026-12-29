from sucore.requests import AuthenticatedRequest

from .models import MemberAccount


class MemberRequest(AuthenticatedRequest):
    """For annotations only: the request inside a view that uses one of the
    account permissions, which set `member_account`."""

    member_account: MemberAccount
