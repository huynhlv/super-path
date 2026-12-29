from datetime import datetime
from typing import TYPE_CHECKING

from django.db import models

if TYPE_CHECKING:
    from su_auth.models import LoginAttempt


class LoginAttemptQuerySet(models.QuerySet['LoginAttempt']):
    def for_username(self, username_key: str) -> 'LoginAttemptQuerySet':
        return self.filter(username_key=username_key)

    def since(self, start: datetime) -> 'LoginAttemptQuerySet':
        return self.filter(attempted_at__gt=start)

    def until(self, end: datetime) -> 'LoginAttemptQuerySet':
        return self.filter(attempted_at__lte=end)
