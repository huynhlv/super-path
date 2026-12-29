from datetime import datetime
from typing import TYPE_CHECKING

from django.db import models

if TYPE_CHECKING:
    from su_auth.models import AuthSession


class AuthSessionQuerySet(models.QuerySet['AuthSession']):
    def not_revoked(self) -> 'AuthSessionQuerySet':
        return self.filter(revoked_at=None)

    def active(self, now: datetime) -> 'AuthSessionQuerySet':
        return self.not_revoked().filter(expires_at__gt=now)

    def expired(self, now: datetime) -> 'AuthSessionQuerySet':
        return self.filter(expires_at__lte=now)
