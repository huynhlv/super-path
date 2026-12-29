from typing import cast

from django.contrib.auth.models import User
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework_simplejwt.exceptions import InvalidToken
from rest_framework_simplejwt.tokens import Token

from .constants.sessions import SESSION_CLAIM
from .services.sessions import is_session_active


class SessionJWTAuthentication(JWTAuthentication):
    """Also reject access tokens whose session has been revoked."""

    # Simple JWT allows any user model; this project has only one.
    def get_user(self, validated_token: Token) -> User:  # type: ignore[override]
        user = cast(User, super().get_user(validated_token))
        if not is_session_active(validated_token.get(SESSION_CLAIM), user):
            raise InvalidToken()
        return user
