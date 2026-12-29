from typing import TYPE_CHECKING

from django.contrib.auth.models import User
from django.db import models

if TYPE_CHECKING:
    from su_accounts.models import MemberAccount


class MemberAccountQuerySet(models.QuerySet['MemberAccount']):
    def owned_by(self, user: User) -> 'MemberAccountQuerySet':
        return self.filter(user=user)
