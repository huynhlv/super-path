from datetime import datetime

from django.contrib.auth.models import User
from rest_framework_simplejwt.token_blacklist.models import BlacklistedToken

from su_auth.constants.sessions import SessionRevokedReason
from su_auth.models import AuthSession


def create_session(user: User, expires_at: datetime) -> AuthSession:
    return AuthSession.objects.create(user=user, expires_at=expires_at)


def is_active(sid: str, user: User, now: datetime) -> bool:
    return AuthSession.objects.active(now).filter(sid=sid, user=user).exists()


# Call the lock functions inside a transaction, which holds the lock until it
# ends. They return None for a session that is unknown or already revoked.


def lock_session(sid: str | None) -> AuthSession | None:
    if sid is None:
        return None
    return AuthSession.objects.select_for_update().not_revoked().filter(sid=sid).first()


def lock_session_with_user(sid: str | None) -> AuthSession | None:
    """The user is loaded but not locked."""
    if sid is None:
        return None
    return (
        AuthSession.objects.select_for_update(of=('self',))
        .select_related('user')
        .not_revoked()
        .filter(sid=sid)
        .first()
    )


def extend_session(session: AuthSession, expires_at: datetime) -> None:
    session.expires_at = expires_at
    session.save(update_fields=['expires_at'])


def revoke_session(session: AuthSession, reason: SessionRevokedReason, now: datetime) -> None:
    session.revoked_at = now
    session.revoked_reason = reason
    session.save(update_fields=['revoked_at', 'revoked_reason'])


def find_spent_token(jti: str) -> BlacklistedToken | None:
    """The record of a refresh token that was already rotated."""
    return BlacklistedToken.objects.filter(token__jti=jti).first()


def delete_expired_sessions(now: datetime) -> None:
    AuthSession.objects.expired(now).delete()
