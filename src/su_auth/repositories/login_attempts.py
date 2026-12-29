from datetime import datetime

from su_auth.models import LoginAttempt


def record_attempt(username_key: str) -> LoginAttempt:
    return LoginAttempt.objects.create(username_key=username_key)


def count_attempts(username_key: str, since: datetime) -> int:
    return LoginAttempt.objects.for_username(username_key).since(since).count()


def find_oldest_attempt(username_key: str, since: datetime) -> LoginAttempt | None:
    return (
        LoginAttempt.objects.for_username(username_key).since(since)
        .order_by('attempted_at').first()
    )


def delete_attempt(attempt: LoginAttempt) -> None:
    attempt.delete()


def delete_attempts_for(username_key: str) -> None:
    LoginAttempt.objects.for_username(username_key).delete()


def delete_attempts_until(end: datetime) -> None:
    LoginAttempt.objects.until(end).delete()
