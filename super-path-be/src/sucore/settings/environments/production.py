from ..configs.base import *  # noqa: F403
from ..configs.base import env

DEBUG = False

SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True

# Turn off only if something in front of Django already redirects to HTTPS.
SECURE_SSL_REDIRECT = env.bool('SECURE_SSL_REDIRECT', default=True)
# Browsers remember this, so start with an hour and raise it once HTTPS works.
SECURE_HSTS_SECONDS = env.int('SECURE_HSTS_SECONDS', default=3600)

# Only behind a proxy that always sets or removes this header itself. Otherwise
# a client could claim to use HTTPS.
if env.bool('TRUST_PROXY_SSL_HEADER', default=False):
    SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')

# Django's own defaults only email errors when DEBUG is off. Write everything to
# stderr instead, where the container or service manager collects it.
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'line': {'format': '%(asctime)s %(levelname)s %(name)s %(message)s'},
    },
    'handlers': {'console': {'class': 'logging.StreamHandler', 'formatter': 'line'}},
    'root': {'handlers': ['console'], 'level': 'INFO'},
    'loggers': {'django': {'handlers': [], 'level': 'INFO', 'propagate': True}},
}
