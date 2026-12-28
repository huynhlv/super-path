from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework_simplejwt.exceptions import InvalidToken

from .services import SESSION_CLAIM, is_session_active


class SessionJWTAuthentication(JWTAuthentication):
    """Also reject access tokens whose session has been revoked."""

    def get_user(self, validated_token):
        user = super().get_user(validated_token)
        if not is_session_active(validated_token.get(SESSION_CLAIM), user):
            raise InvalidToken()
        return user
