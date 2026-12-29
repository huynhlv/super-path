import logging

from django.conf import settings
from django.contrib.auth.models import User
from django.db import transaction
from django.utils import timezone
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.settings import api_settings
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.utils import datetime_from_epoch

from su_auth.constants.sessions import SESSION_CLAIM, SessionRevokedReason
from su_auth.entities.tokens import TokenPair
from su_auth.models import AuthSession
from su_auth.repositories import auth_sessions, session_cache

logger = logging.getLogger(__name__)


class SessionRefreshToken(RefreshToken):
    def check_blacklist(self) -> None:
        """Left to `rotate_session`, which must tell a reused token from an
        invalid one, and checks while holding the session lock."""


def _decode(raw_token: str) -> SessionRefreshToken:
    # Simple JWT accepts an encoded token here, but annotates it as a Token.
    return SessionRefreshToken(raw_token)  # type: ignore[arg-type]


def start_session(user: User) -> SessionRefreshToken:
    token = SessionRefreshToken()
    with transaction.atomic():
        session = auth_sessions.create_session(user, datetime_from_epoch(token['exp']))
        token[api_settings.USER_ID_CLAIM] = str(user.pk)
        token[SESSION_CLAIM] = str(session.sid)
        token.outstand()
    return token


def is_session_active(sid: str | None, user: User) -> bool:
    if sid is None:
        return False
    owner = session_cache.get_session_owner(sid)
    if owner is not None:
        return owner == user.pk
    active = auth_sessions.is_active(sid, user, timezone.now())
    if active:
        session_cache.remember_active(sid, user.pk)
    return active


def rotate_session(raw_token: str) -> TokenPair:
    """Exchange a refresh token for a new pair. Raises TokenError if refused."""
    token = _decode(raw_token)
    # Raise only after the block, so that a revocation is committed.
    with transaction.atomic():
        tokens = _rotate(token)
    if tokens is None:
        raise TokenError('Session is no longer valid')
    return tokens


def _rotate(token: SessionRefreshToken) -> TokenPair | None:
    session = auth_sessions.lock_session_with_user(token.get(SESSION_CLAIM))
    if session is None or not session.user.is_active:
        return None

    spent = auth_sessions.find_spent_token(token[api_settings.JTI_CLAIM])
    if spent:
        # Requests sent together can carry the same token, so an immediate repeat
        # is only refused. A later one means that two parties hold the token.
        if timezone.now() - spent.blacklisted_at > settings.AUTH_REFRESH_REUSE_GRACE:
            _revoke(session, SessionRevokedReason.TOKEN_REUSE)
            logger.warning('Refresh token reused; session %s revoked', session.sid)
        return None

    access = str(token.access_token)
    token.blacklist()
    token.set_jti()
    token.set_exp()
    token.set_iat()
    token.outstand()
    auth_sessions.extend_session(session, datetime_from_epoch(token['exp']))
    return {'access': access, 'refresh': str(token)}


def end_session(raw_token: str) -> None:
    """Revoke the session a refresh token belongs to. Safe to repeat."""
    try:
        token = _decode(raw_token)
    except TokenError:
        return  # Expired or invalid, so there is nothing left to revoke.
    with transaction.atomic():
        session = auth_sessions.lock_session(token.get(SESSION_CLAIM))
        if session:
            _revoke(session, SessionRevokedReason.LOGOUT)


def _revoke(session: AuthSession, reason: SessionRevokedReason) -> None:
    auth_sessions.revoke_session(session, reason, timezone.now())
    transaction.on_commit(lambda: session_cache.remember_revoked(session.sid))
