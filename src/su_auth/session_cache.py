"""Remembers session checks in Redis. Postgres stays the source of truth: when
Redis is down or empty, every check simply goes to the database.

Values are plain integers, which Django stores without pickling.
"""
import logging

from django.conf import settings
from django.core.cache import cache
from redis.exceptions import RedisError

logger = logging.getLogger(__name__)

REVOKED = 0  # Never a primary key.


def _key(sid):
    return f'auth-session:{sid}'


def get_session_owner(sid):
    """The owner's primary key, REVOKED, or None when Redis cannot tell."""
    try:
        return cache.get(_key(sid))
    except RedisError as error:
        logger.warning('Session cache read failed: %s', error)
        return None


def remember_active(sid, user_id):
    try:
        # add() never overwrites, so a check that started before a logout
        # cannot replace the REVOKED marker the logout left behind.
        cache.add(_key(sid), user_id, settings.AUTH_SESSION_CACHE_SECONDS)
    except RedisError as error:
        logger.warning('Session cache write failed: %s', error)


def remember_revoked(sid):
    try:
        cache.set(_key(sid), REVOKED, settings.SIMPLE_JWT['ACCESS_TOKEN_LIFETIME'].total_seconds())
    except RedisError as error:
        # An "active" entry may now outlive the logout, until it expires.
        logger.error('Session %s revoked but not in the cache: %s', sid, error)
