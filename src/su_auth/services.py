import logging
import math
from typing import TypedDict

from django.conf import settings
from django.contrib.auth.models import User
from django.db import transaction
from django.utils import timezone
from django.utils.crypto import salted_hmac
from django.utils.translation import gettext as _
from rest_framework.exceptions import Throttled
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.settings import api_settings
from rest_framework_simplejwt.token_blacklist.models import BlacklistedToken
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.utils import datetime_from_epoch

from . import session_cache
from .models import AuthSession, LoginAttempt

logger = logging.getLogger(__name__)

SESSION_CLAIM = 'sid'


class TokenPair(TypedDict):
    access: str
    refresh: str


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
        session = AuthSession.objects.create(
            user=user, expires_at=datetime_from_epoch(token['exp']),
        )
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
    active = AuthSession.objects.filter(
        sid=sid, user=user, revoked_at=None, expires_at__gt=timezone.now(),
    ).exists()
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
    session = (
        AuthSession.objects.select_for_update(of=('self',))
        .select_related('user')
        .filter(sid=token.get(SESSION_CLAIM), revoked_at=None)
        .first()
    )
    if session is None or not session.user.is_active:
        return None

    spent = BlacklistedToken.objects.filter(
        token__jti=token[api_settings.JTI_CLAIM],
    ).first()
    if spent:
        # Requests sent together can carry the same token, so an immediate repeat
        # is only refused. A later one means that two parties hold the token.
        if timezone.now() - spent.blacklisted_at > settings.AUTH_REFRESH_REUSE_GRACE:
            _revoke(session, AuthSession.RevokedReason.TOKEN_REUSE)
            logger.warning('Refresh token reused; session %s revoked', session.sid)
        return None

    access = str(token.access_token)
    token.blacklist()
    token.set_jti()
    token.set_exp()
    token.set_iat()
    token.outstand()
    session.expires_at = datetime_from_epoch(token['exp'])
    session.save(update_fields=['expires_at'])
    return {'access': access, 'refresh': str(token)}


def end_session(raw_token: str) -> None:
    """Revoke the session a refresh token belongs to. Safe to repeat."""
    try:
        token = _decode(raw_token)
    except TokenError:
        return  # Expired or invalid, so there is nothing left to revoke.
    with transaction.atomic():
        session = (
            AuthSession.objects.select_for_update()
            .filter(sid=token.get(SESSION_CLAIM), revoked_at=None)
            .first()
        )
        if session:
            _revoke(session, AuthSession.RevokedReason.LOGOUT)


def _revoke(session: AuthSession, reason: AuthSession.RevokedReason) -> None:
    session.revoked_at = timezone.now()
    session.revoked_reason = reason
    session.save(update_fields=['revoked_at', 'revoked_reason'])
    transaction.on_commit(lambda: session_cache.remember_revoked(session.sid))


def _username_key(username: str) -> str:
    return salted_hmac('su_auth.login', username, algorithm='sha256').hexdigest()


def register_login_attempt(username: str) -> None:
    """Count an attempt before its password is checked, so that parallel
    guesses cannot slip past the limit. Raises Throttled over the limit."""
    now = timezone.now()
    key = _username_key(username)
    attempt = LoginAttempt.objects.create(username_key=key)
    recent = LoginAttempt.objects.filter(
        username_key=key, attempted_at__gt=now - settings.AUTH_LOGIN_ATTEMPT_WINDOW,
    )
    if recent.count() <= settings.AUTH_LOGIN_ATTEMPT_LIMIT:
        return
    # Refused attempts do not count, or retrying would extend the wait forever.
    attempt.delete()
    oldest = recent.order_by('attempted_at').first()
    error = Throttled(detail=_('Too many sign-in attempts. Please try again later.'))
    if oldest:
        wait = oldest.attempted_at + settings.AUTH_LOGIN_ATTEMPT_WINDOW - now
        # Sent as Retry-After. The stubs do not declare this attribute.
        error.wait = max(1, math.ceil(wait.total_seconds()))  # type: ignore[attr-defined]
    raise error


def clear_login_attempts(username: str) -> None:
    LoginAttempt.objects.filter(username_key=_username_key(username)).delete()


def delete_expired_auth_state() -> None:
    now = timezone.now()
    AuthSession.objects.filter(expires_at__lte=now).delete()
    LoginAttempt.objects.filter(
        attempted_at__lte=now - settings.AUTH_LOGIN_ATTEMPT_WINDOW,
    ).delete()
