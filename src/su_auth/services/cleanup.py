from django.conf import settings
from django.utils import timezone

from su_auth.repositories import auth_sessions, login_attempts


def delete_expired_auth_state() -> None:
    now = timezone.now()
    auth_sessions.delete_expired_sessions(now)
    login_attempts.delete_attempts_until(now - settings.AUTH_LOGIN_ATTEMPT_WINDOW)
