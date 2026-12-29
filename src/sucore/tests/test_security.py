from datetime import timedelta
from typing import TYPE_CHECKING, Any
from unittest.mock import patch

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.core.management import call_command
from django.db.models import Manager, Model, QuerySet
from django.test import Client, TestCase
from django.urls import reverse
from django.utils import timezone
from redis.exceptions import ConnectionError as RedisConnectionError
from rest_framework_simplejwt.token_blacklist.models import BlacklistedToken, OutstandingToken
from rest_framework_simplejwt.tokens import AccessToken, RefreshToken

from su_auth.models import AuthSession, LoginAttempt
from su_auth.repositories.session_cache import remember_active
from sucore.hashids import decode_id, encode_id

if TYPE_CHECKING:
    from django.test.client import _MonkeyPatchedWSGIResponse


class HashidsTests(TestCase):
    def test_round_trip_does_not_expose_database_values(self) -> None:
        public_id = encode_id(42)

        self.assertNotIn('42', public_id)
        self.assertEqual(decode_id(public_id), 42)


class JwtAuthenticationTests(TestCase):
    ORIGIN = 'https://app.example.test'
    PASSWORD = 'Synthetic-Password-123'

    def setUp(self) -> None:
        self.enterContext(self.settings(
            CORS_ALLOWED_ORIGINS=[self.ORIGIN],
            AUTH_REFRESH_COOKIE_SECURE=True,
            CACHES={'default': {'BACKEND': 'django.core.cache.backends.locmem.LocMemCache'}},
        ))
        cache.clear()
        self.user = get_user_model().objects.create_user(
            username='synthetic-member',
            password=self.PASSWORD,
        )

    def post(
        self,
        name: str,
        data: dict[str, Any] | None = None,
        origin: str | None = ORIGIN,
        client: Client | None = None,
    ) -> '_MonkeyPatchedWSGIResponse':
        headers = {'Origin': origin} if origin else {}
        # TestCase never commits, so run the cache updates that wait for a commit.
        with self.captureOnCommitCallbacks(execute=True):
            return (client or self.client).post(
                reverse(name), data or {}, content_type='application/json', headers=headers,
            )

    def login(self, **kwargs: Any) -> '_MonkeyPatchedWSGIResponse':
        return self.post(
            'token_obtain_pair',
            {'username': self.user.username, 'password': self.PASSWORD},
            **kwargs,
        )

    def client_with_cookie(self, value: str) -> Client:
        client = Client()
        client.cookies[settings.AUTH_REFRESH_COOKIE_NAME] = value
        return client

    def test_login_returns_access_token_and_protected_refresh_cookie(self) -> None:
        response = self.login()

        self.assertEqual(response.status_code, 200)
        self.assertEqual(set(response.json()), {'access'})
        cookie = response.cookies[settings.AUTH_REFRESH_COOKIE_NAME]
        self.assertTrue(cookie.value)
        self.assertTrue(cookie['httponly'])
        self.assertTrue(cookie['secure'])
        self.assertEqual(cookie['samesite'], 'Strict')
        self.assertEqual(cookie['path'], '/api/v1/auth/')
        self.assertEqual(cookie['max-age'], 7 * 24 * 60 * 60)

    def test_failed_login_sets_no_cookie(self) -> None:
        response = self.post('token_obtain_pair', {'username': 'nobody', 'password': 'wrong'})

        self.assertEqual(response.status_code, 401)
        self.assertNotIn(settings.AUTH_REFRESH_COOKIE_NAME, response.cookies)

    def test_login_without_origin_is_allowed_for_non_browser_clients(self) -> None:
        self.assertEqual(self.login(origin=None).status_code, 200)

    def test_untrusted_origin_is_rejected_everywhere(self) -> None:
        self.assertEqual(self.login(origin='https://evil.test').status_code, 403)
        self.login()
        for name in ('token_refresh', 'logout'):
            for origin in ('https://evil.test', 'null', None):
                with self.subTest(name=name, origin=origin):
                    self.assertEqual(self.post(name, origin=origin).status_code, 403)
        # The rejected logout did not revoke the session.
        self.assertEqual(self.post('token_refresh').status_code, 200)

    def test_refresh_rotates_cookie_and_revokes_the_old_token(self) -> None:
        old = self.login().cookies[settings.AUTH_REFRESH_COOKIE_NAME].value

        response = self.post('token_refresh')

        self.assertEqual(response.status_code, 200)
        self.assertEqual(set(response.json()), {'access'})
        self.assertNotEqual(response.cookies[settings.AUTH_REFRESH_COOKIE_NAME].value, old)
        replay = self.post('token_refresh', client=self.client_with_cookie(old))
        self.assertEqual(replay.status_code, 401)

    def test_refresh_without_valid_session_is_unauthorized(self) -> None:
        self.assertEqual(self.post('token_refresh').status_code, 401)
        garbage = self.client_with_cookie('not-a-token')
        self.assertEqual(self.post('token_refresh', client=garbage).status_code, 401)

    def test_refresh_is_unauthorized_after_user_is_deleted(self) -> None:
        self.login()
        self.user.delete()

        self.assertEqual(self.post('token_refresh').status_code, 401)

    def test_refresh_token_in_body_is_ignored(self) -> None:
        token = self.login().cookies[settings.AUTH_REFRESH_COOKIE_NAME].value

        response = self.post('token_refresh', {'refresh': token}, client=Client())

        self.assertEqual(response.status_code, 401)

    def test_logout_revokes_token_and_clears_cookie(self) -> None:
        token = self.login().cookies[settings.AUTH_REFRESH_COOKIE_NAME].value

        response = self.post('logout')

        self.assertEqual(response.status_code, 204)
        cookie = response.cookies[settings.AUTH_REFRESH_COOKIE_NAME]
        self.assertEqual((cookie.value, cookie['max-age'], cookie['path']), ('', 0, '/api/v1/auth/'))
        replay = self.post('token_refresh', client=self.client_with_cookie(token))
        self.assertEqual(replay.status_code, 401)

    def test_logout_without_session_succeeds(self) -> None:
        self.assertEqual(self.post('logout').status_code, 204)

    def test_cors_allows_credentials_for_trusted_origin(self) -> None:
        response = self.login()

        self.assertEqual(response.headers['Access-Control-Allow-Origin'], self.ORIGIN)
        self.assertEqual(response.headers['Access-Control-Allow-Credentials'], 'true')

    def read_account(self, access: AccessToken | str) -> int:
        """404 means signed in, because this user has no member account."""
        return self.client.get(
            reverse('member_account'), headers={'Authorization': f'Bearer {access}'},
        ).status_code

    def age(self, queryset: Manager[Any] | QuerySet[Any], field: str, delta: timedelta) -> None:
        queryset.update(**{field: timezone.now() - delta})

    def test_logout_revokes_access_tokens_of_that_session_only(self) -> None:
        other = self.login(client=Client()).json()['access']
        first = self.login().json()['access']
        renewed = self.post('token_refresh').json()['access']
        self.assertEqual([self.read_account(t) for t in (first, renewed, other)], [404] * 3)

        self.post('logout')

        self.assertEqual([self.read_account(t) for t in (first, renewed, other)], [401, 401, 404])
        self.assertEqual(AuthSession.objects.get(revoked_reason='logout').user, self.user)

    def test_tokens_without_a_session_are_rejected(self) -> None:
        self.assertEqual(self.read_account(AccessToken.for_user(self.user)), 401)
        client = self.client_with_cookie(str(RefreshToken.for_user(self.user)))
        self.assertEqual(self.post('token_refresh', client=client).status_code, 401)

    def test_reusing_an_old_refresh_token_ends_the_session(self) -> None:
        old = self.login().cookies[settings.AUTH_REFRESH_COOKIE_NAME].value
        access = self.post('token_refresh').json()['access']
        self.age(BlacklistedToken.objects, 'blacklisted_at', timedelta(minutes=1))

        with self.assertLogs('su_auth.services.sessions', 'WARNING'):
            replay = self.post('token_refresh', client=self.client_with_cookie(old))

        self.assertEqual(replay.status_code, 401)
        self.assertEqual(self.read_account(access), 401)
        self.assertEqual(self.post('token_refresh').status_code, 401)
        self.assertEqual(AuthSession.objects.get().revoked_reason, 'token_reuse')

    def test_simultaneous_refresh_does_not_end_the_session(self) -> None:
        old = self.login().cookies[settings.AUTH_REFRESH_COOKIE_NAME].value
        self.post('token_refresh')

        replay = self.post('token_refresh', client=self.client_with_cookie(old))

        self.assertEqual(replay.status_code, 401)
        self.assertEqual(self.post('token_refresh').status_code, 200)

    def test_refresh_is_unauthorized_for_a_disabled_user(self) -> None:
        self.login()
        self.user.is_active = False
        self.user.save()

        self.assertEqual(self.post('token_refresh').status_code, 401)

    def fail_login(self, username: str | None = None) -> '_MonkeyPatchedWSGIResponse':
        return self.post('token_obtain_pair', {
            'username': username or self.user.username, 'password': 'wrong',
        })

    def test_repeated_failures_block_that_username_until_the_window_passes(self) -> None:
        for _ in range(settings.AUTH_LOGIN_ATTEMPT_LIMIT):
            self.assertEqual(self.fail_login().status_code, 401)

        blocked = self.login()

        self.assertEqual(blocked.status_code, 429)
        self.assertTrue(0 < int(blocked.headers['Retry-After']) <= 900)
        self.assertNotIn(settings.AUTH_REFRESH_COOKIE_NAME, blocked.cookies)
        self.assertEqual(LoginAttempt.objects.count(), settings.AUTH_LOGIN_ATTEMPT_LIMIT)
        self.assertEqual(self.fail_login('someone-else').status_code, 401)

        self.age(LoginAttempt.objects, 'attempted_at', settings.AUTH_LOGIN_ATTEMPT_WINDOW)
        self.assertEqual(self.login().status_code, 200)

    def test_successful_login_resets_the_failure_count(self) -> None:
        self.fail_login()
        self.login()

        self.assertFalse(LoginAttempt.objects.exists())

    def test_flush_deletes_only_expired_state(self) -> None:
        self.login()
        self.login(client=Client())
        self.fail_login()
        self.fail_login('someone-else')
        expired: dict[type[Model], str] = {
            AuthSession: 'expires_at', OutstandingToken: 'expires_at', LoginAttempt: 'attempted_at',
        }
        for model, field in expired.items():
            first = model._default_manager.order_by('pk')[0]
            self.age(model._default_manager.filter(pk=first.pk), field, timedelta(days=1))

        call_command('flush_auth_state', verbosity=0)

        for model in expired:
            with self.subTest(model=model.__name__):
                self.assertEqual(model._default_manager.count(), 1)

    def test_session_check_is_cached(self) -> None:
        access = self.login().json()['access']
        self.read_account(access)

        with patch('su_auth.repositories.auth_sessions.is_active') as query:
            self.assertEqual(self.read_account(access), 404)

        query.assert_not_called()

    def test_a_check_racing_a_logout_cannot_restore_the_session(self) -> None:
        access = self.login().json()['access']
        self.post('logout')

        remember_active(AuthSession.objects.get().sid, self.user.pk)

        self.assertEqual(self.read_account(access), 401)

    def test_a_cached_session_is_not_valid_for_another_user(self) -> None:
        self.read_account(self.login().json()['access'])
        other = get_user_model().objects.create_user('other-member')
        forged = AccessToken.for_user(other)
        forged['sid'] = str(AuthSession.objects.get().sid)

        self.assertEqual(self.read_account(forged), 401)

    def test_sessions_work_and_can_be_revoked_while_redis_is_down(self) -> None:
        down = RedisConnectionError('down')
        with (
            patch.object(cache, 'get', side_effect=down),
            patch.object(cache, 'add', side_effect=down),
            patch.object(cache, 'set', side_effect=down),
            self.assertLogs('su_auth.repositories.session_cache', 'WARNING'),
        ):
            access = self.login().json()['access']
            self.assertEqual(self.read_account(access), 404)
            self.assertEqual(self.post('logout').status_code, 204)
            self.assertEqual(self.read_account(access), 401)
