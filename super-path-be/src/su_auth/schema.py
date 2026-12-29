"""Describes this project's authentication in the generated API schema."""
from drf_spectacular.contrib.rest_framework_simplejwt import SimpleJWTScheme


class SessionJWTScheme(SimpleJWTScheme):  # type: ignore[no-untyped-call]
    target_class = 'su_auth.authentication.SessionJWTAuthentication'
