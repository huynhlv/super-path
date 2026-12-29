import math

from django.conf import settings
from django.utils import timezone
from django.utils.crypto import salted_hmac
from django.utils.translation import gettext as _
from rest_framework.exceptions import Throttled

from su_auth.repositories import login_attempts


def _username_key(username: str) -> str:
    return salted_hmac('su_auth.login', username, algorithm='sha256').hexdigest()


def register_login_attempt(username: str) -> None:
    """Count an attempt before its password is checked, so that parallel
    guesses cannot slip past the limit. Raises Throttled over the limit."""
    now = timezone.now()
    since = now - settings.AUTH_LOGIN_ATTEMPT_WINDOW
    key = _username_key(username)
    attempt = login_attempts.record_attempt(key)
    if login_attempts.count_attempts(key, since) <= settings.AUTH_LOGIN_ATTEMPT_LIMIT:
        return
    # Refused attempts do not count, or retrying would extend the wait forever.
    login_attempts.delete_attempt(attempt)
    oldest = login_attempts.find_oldest_attempt(key, since)
    error = Throttled(detail=_('Too many sign-in attempts. Please try again later.'))
    if oldest:
        wait = oldest.attempted_at + settings.AUTH_LOGIN_ATTEMPT_WINDOW - now
        # Sent as Retry-After. The stubs do not declare this attribute.
        error.wait = max(1, math.ceil(wait.total_seconds()))  # type: ignore[attr-defined]
    raise error


def clear_login_attempts(username: str) -> None:
    login_attempts.delete_attempts_for(_username_key(username))
