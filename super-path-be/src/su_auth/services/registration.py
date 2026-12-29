from django.db import IntegrityError, transaction
from django.utils.translation import gettext as _
from rest_framework.exceptions import ValidationError

from su_accounts.services.accounts import open_account
from su_auth.entities.tokens import TokenPair
from su_auth.repositories import users

from .sessions import start_session


def _username_taken() -> ValidationError:
    return ValidationError({'username': [_('This username is already taken.')]})


def register_member(username: str, password: str) -> TokenPair:
    """Create a member with an empty account and sign them in, all or nothing.
    The caller has validated both values."""
    if users.username_is_taken(username):
        raise _username_taken()
    with transaction.atomic():
        try:
            with transaction.atomic():
                user = users.create_user(username, password)
        except IntegrityError as exc:  # Someone else took it just now.
            raise _username_taken() from exc
        open_account(user)
        token = start_session(user)
    return {'access': str(token.access_token), 'refresh': str(token)}
