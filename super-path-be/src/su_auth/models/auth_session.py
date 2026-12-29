import uuid

from django.conf import settings
from django.db import models

from su_auth.constants.sessions import SessionRevokedReason
from su_auth.managers.auth_session import AuthSessionQuerySet


class AuthSession(models.Model):
    """One sign-in. Every token issued from it carries its `sid`, so revoking
    this row ends the access and refresh tokens together."""

    RevokedReason = SessionRevokedReason

    sid = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='auth_sessions')
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField(db_index=True)
    revoked_at = models.DateTimeField(null=True, blank=True)
    revoked_reason = models.CharField(max_length=16, choices=RevokedReason.choices, blank=True)

    objects = AuthSessionQuerySet.as_manager()
