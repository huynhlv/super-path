from django.contrib.auth.models import User
from rest_framework.request import Request


class AuthenticatedRequest(Request):
    """For annotations only: the request inside a view that requires sign-in,
    where `user` cannot be anonymous."""

    user: User
