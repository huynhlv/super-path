from typing import Any

from django.contrib.auth.models import User
from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

from su_auth.services.login_attempts import clear_login_attempts, register_login_attempt
from su_auth.services.sessions import SessionRefreshToken, start_session


class CredentialsSerializer(serializers.Serializer[Any]):
    """For the API schema only; `LoginSerializer` checks them."""

    username = serializers.CharField()
    password = serializers.CharField()


class AccessTokenSerializer(serializers.Serializer[Any]):
    """The refresh token is set as a cookie."""

    access = serializers.CharField()


class LoginSerializer(TokenObtainPairSerializer):
    def validate(self, attrs: dict[str, Any]) -> dict[str, str]:
        username = attrs[self.username_field]
        register_login_attempt(username)
        data = super().validate(attrs)
        clear_login_attempts(username)
        return data

    # Simple JWT allows any user model; this project has only one.
    @classmethod
    def get_token(cls, user: User) -> SessionRefreshToken:  # type: ignore[override]
        return start_session(user)
