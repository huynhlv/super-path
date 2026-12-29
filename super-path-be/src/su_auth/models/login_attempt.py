from django.db import models

from su_auth.managers.login_attempt import LoginAttemptQuerySet


class LoginAttempt(models.Model):
    """A sign-in that has not succeeded. The username is stored as a keyed hash,
    because people sometimes type a password into that field."""

    username_key = models.CharField(max_length=64)
    attempted_at = models.DateTimeField(auto_now_add=True, db_index=True)

    objects = LoginAttemptQuerySet.as_manager()

    class Meta:
        indexes = [models.Index(fields=['username_key', 'attempted_at'])]
