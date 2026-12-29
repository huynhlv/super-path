from django.conf import settings
from django.utils.translation import gettext as _
from rest_framework.exceptions import PermissionDenied
from rest_framework.request import Request


def check_origin(request: Request, *, required: bool) -> None:
    """Reject cross-site requests, which could otherwise ride on the cookie.

    Browsers always send Origin on POST. Login accepts a missing Origin so
    that non-browser clients can still obtain an access token.
    """
    origin = request.headers.get('Origin')
    if origin is None and not required:
        return
    if origin not in settings.CORS_ALLOWED_ORIGINS:
        raise PermissionDenied(_('Untrusted request origin.'))
