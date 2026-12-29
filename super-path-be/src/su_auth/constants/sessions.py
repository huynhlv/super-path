from django.db import models

# The token claim that names the session.
SESSION_CLAIM = 'sid'


class SessionRevokedReason(models.TextChoices):
    LOGOUT = 'logout', 'Logout'
    TOKEN_REUSE = 'token_reuse', 'Refresh token reuse'
