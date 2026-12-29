"""Shared by the commands that create synthetic users."""
from django.conf import settings
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.core.management.base import CommandError


def read_demo_password() -> str:
    """The password chosen by whoever runs the command. Raises CommandError if
    it is missing or weak, or outside development."""
    if not settings.DEBUG:
        raise CommandError('Demo users can only be created when DEBUG is on.')
    password: str = settings.DEMO_PASSWORD
    if not password:
        raise CommandError('Set DEMO_PASSWORD to a password of your choice.')
    try:
        validate_password(password)
    except ValidationError as exc:
        raise CommandError(['DEMO_PASSWORD is too weak.', *exc.messages]) from exc
    return password
