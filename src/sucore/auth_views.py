"""JWT endpoints that keep the refresh token in an HttpOnly cookie.

Only the short-lived access token is returned in a response body. The refresh
token is never readable by JavaScript.
"""
from django.conf import settings
from django.contrib.auth import get_user_model
from django.utils.translation import gettext as _
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response
from rest_framework_simplejwt.exceptions import InvalidToken, TokenError
from rest_framework_simplejwt.serializers import (
    TokenObtainPairSerializer,
    TokenRefreshSerializer,
)
from rest_framework_simplejwt.settings import api_settings
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenViewBase


def check_origin(request, *, required):
    """Reject cross-site requests, which could otherwise ride on the cookie.

    Browsers always send Origin on POST. Login accepts a missing Origin so
    that non-browser clients can still obtain an access token.
    """
    origin = request.headers.get('Origin')
    if origin is None and not required:
        return
    if origin not in settings.CORS_ALLOWED_ORIGINS:
        raise PermissionDenied(_('Untrusted request origin.'))


def token_response(tokens):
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
    serializer_class = TokenObtainPairSerializer

    def post(self, request, *args, **kwargs):
        check_origin(request, required=False)
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        return token_response(serializer.validated_data)


class RefreshView(TokenViewBase):
    serializer_class = TokenRefreshSerializer

    def post(self, request, *args, **kwargs):
        check_origin(request, required=True)
        token = request.COOKIES.get(settings.AUTH_REFRESH_COOKIE_NAME)
        if not token:
            raise InvalidToken()
        serializer = self.get_serializer(data={'refresh': token})
        try:
            serializer.is_valid(raise_exception=True)
        except (TokenError, get_user_model().DoesNotExist) as exc:
            # The cookie is left alone: another tab may just have rotated it.
            raise InvalidToken() from exc
        return token_response(serializer.validated_data)


class LogoutView(TokenViewBase):
    """Revoke the refresh token. The cookie itself is the credential, so this
    works after the access token has expired, and is safe to repeat."""

    def post(self, request, *args, **kwargs):
        check_origin(request, required=True)
        token = request.COOKIES.get(settings.AUTH_REFRESH_COOKIE_NAME)
        if token:
            try:
                RefreshToken(token).blacklist()
            except TokenError:
                pass  # Already expired or revoked.
        response = Response(status=204)
        response.delete_cookie(
            settings.AUTH_REFRESH_COOKIE_NAME,
            path=settings.AUTH_REFRESH_COOKIE_PATH,
            samesite='Strict',
        )
        return response
