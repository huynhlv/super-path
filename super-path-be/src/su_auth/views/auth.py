"""JWT endpoints that keep the refresh token in an HttpOnly cookie.

Only the short-lived access token is returned in a response body. The refresh
token is never readable by JavaScript.
"""
from django.conf import settings
from drf_spectacular.utils import extend_schema
from rest_framework.decorators import action
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.viewsets import ViewSet
from rest_framework_simplejwt.authentication import AUTH_HEADER_TYPES
from rest_framework_simplejwt.exceptions import InvalidToken, TokenError
from rest_framework_simplejwt.settings import api_settings

from su_auth.entities.tokens import TokenPair
from su_auth.serializers.login import AccessTokenSerializer, CredentialsSerializer, LoginSerializer
from su_auth.serializers.register import RegisterSerializer
from su_auth.services.registration import register_member
from su_auth.services.sessions import end_session, rotate_session
from su_auth.validations.origin import check_origin


def token_response(tokens: TokenPair, status: int = 200) -> Response:
    response = Response({'access': tokens['access']}, status=status)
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


class AuthViewSet(ViewSet):
    """Open to everyone: the password or the cookie is the credential."""

    authentication_classes = ()
    permission_classes = ()

    def get_authenticate_header(self, request: Request) -> str:
        """Without this header, DRF would turn a 401 into a 403."""
        return f'{AUTH_HEADER_TYPES[0]} realm="api"'

    @extend_schema(request=CredentialsSerializer, responses=AccessTokenSerializer)
    @action(detail=False, methods=['post'])
    def login(self, request: Request) -> Response:
        check_origin(request, required=False)
        serializer = LoginSerializer(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        return token_response(serializer.validated_data)

    @extend_schema(request=RegisterSerializer, responses={201: AccessTokenSerializer})
    @action(detail=False, methods=['post'])
    def register(self, request: Request) -> Response:
        """Create a member with an empty account, and sign them in."""
        check_origin(request, required=False)
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        return token_response(register_member(**serializer.validated_data), status=201)

    @extend_schema(request=None, responses=AccessTokenSerializer)
    @action(detail=False, methods=['post'])
    def refresh(self, request: Request) -> Response:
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

    @extend_schema(request=None, responses={204: None})
    @action(detail=False, methods=['post'])
    def logout(self, request: Request) -> Response:
        """Revoke the session, and so every token issued from it. This works
        after the access token has expired, and is safe to repeat."""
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
