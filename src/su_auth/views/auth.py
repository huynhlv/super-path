"""JWT endpoints that keep the refresh token in an HttpOnly cookie.

Only the short-lived access token is returned in a response body. The refresh
token is never readable by JavaScript.
"""
from typing import Any

from django.conf import settings
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework_simplejwt.exceptions import InvalidToken, TokenError
from rest_framework_simplejwt.settings import api_settings
from rest_framework_simplejwt.views import TokenViewBase

from su_auth.entities.tokens import TokenPair
from su_auth.serializers.login import LoginSerializer
from su_auth.services.sessions import end_session, rotate_session
from su_auth.validations.origin import check_origin


def token_response(tokens: TokenPair) -> Response:
    response = Response({'access': tokens['access']})
    response['Cache-Control'] = 'no-store'
    response.set_cookie(
        settings.AUTH_REFRESH_COOKIE_NAME,
        tokens['refresh'],
        max_age=api_settings.REFRESH_TOKEN_LIFETIME,
        path=settings.AUTH_REFRESH_COOKIE_PATH,
        secure=settings.AUTH_REFRESH_COOKIE_SECURE,
        httponly=True,
        samesite='Strict',
    )
    return response


class LoginView(TokenViewBase):
    serializer_class = LoginSerializer

    def post(self, request: Request, *args: Any, **kwargs: Any) -> Response:
        check_origin(request, required=False)
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        return token_response(serializer.validated_data)


class RefreshView(TokenViewBase):
    def post(self, request: Request, *args: Any, **kwargs: Any) -> Response:
        check_origin(request, required=True)
        token = request.COOKIES.get(settings.AUTH_REFRESH_COOKIE_NAME)
        if not token:
            raise InvalidToken()
        try:
            tokens = rotate_session(token)
        except TokenError as exc:
            # The cookie is left alone: another tab may just have rotated it.
            raise InvalidToken() from exc
        return token_response(tokens)


class LogoutView(TokenViewBase):
    """Revoke the session, and so every token issued from it. The cookie itself
    is the credential, so this works after the access token has expired, and is
    safe to repeat."""

    def post(self, request: Request, *args: Any, **kwargs: Any) -> Response:
        check_origin(request, required=True)
        token = request.COOKIES.get(settings.AUTH_REFRESH_COOKIE_NAME)
        if token:
            end_session(token)
        response = Response(status=204)
        response.delete_cookie(
            settings.AUTH_REFRESH_COOKIE_NAME,
            path=settings.AUTH_REFRESH_COOKIE_PATH,
            samesite='Strict',
        )
        return response
