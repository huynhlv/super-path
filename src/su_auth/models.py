import uuid

from django.conf import settings
from django.db import models


class AuthSession(models.Model):
    """One sign-in. Every token issued from it carries its `sid`, so revoking
    this row ends the access and refresh tokens together."""

    class RevokedReason(models.TextChoices):
        LOGOUT = 'logout', 'Logout'
        TOKEN_REUSE = 'token_reuse', 'Refresh token reuse'

    sid = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='auth_sessions')
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField(db_index=True)
    revoked_at = models.DateTimeField(null=True, blank=True)
    revoked_reason = models.CharField(max_length=16, choices=RevokedReason.choices, blank=True)


class LoginAttempt(models.Model):
    """A sign-in that has not succeeded. The username is stored as a keyed hash,
    because people sometimes type a password into that field."""

    username_key = models.CharField(max_length=64)
    attempted_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        indexes = [models.Index(fields=['username_key', 'attempted_at'])]
