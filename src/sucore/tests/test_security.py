from django.conf import settings
from django.contrib.auth import get_user_model
from django.test import Client, TestCase
from django.urls import reverse

from sucore.hashids import decode_id, encode_id


class HashidsTests(TestCase):
    def test_round_trip_does_not_expose_database_values(self):
        public_id = encode_id(42)

        self.assertNotIn('42', public_id)
        self.assertEqual(decode_id(public_id), 42)


class JwtAuthenticationTests(TestCase):
    ORIGIN = 'https://app.example.test'
    PASSWORD = 'Synthetic-Password-123'

    def setUp(self):
        self.enterContext(self.settings(
            CORS_ALLOWED_ORIGINS=[self.ORIGIN],
            AUTH_REFRESH_COOKIE_SECURE=True,
        ))
        self.user = get_user_model().objects.create_user(
            username='synthetic-member',
            password=self.PASSWORD,
        )

    def post(self, name, data=None, origin=ORIGIN, client=None):
        headers = {'Origin': origin} if origin else {}
        return (client or self.client).post(
            reverse(name), data or {}, content_type='application/json', headers=headers,
        )

    def login(self, **kwargs):
        return self.post(
            'token_obtain_pair',
            {'username': self.user.username, 'password': self.PASSWORD},
            **kwargs,
        )

    def client_with_cookie(self, value):
        client = Client()
        client.cookies[settings.AUTH_REFRESH_COOKIE_NAME] = value
        return client

    def test_login_returns_access_token_and_protected_refresh_cookie(self):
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

    def test_failed_login_sets_no_cookie(self):
        response = self.post('token_obtain_pair', {'username': 'nobody', 'password': 'wrong'})

        self.assertEqual(response.status_code, 401)
        self.assertNotIn(settings.AUTH_REFRESH_COOKIE_NAME, response.cookies)

    def test_login_without_origin_is_allowed_for_non_browser_clients(self):
        self.assertEqual(self.login(origin=None).status_code, 200)

    def test_untrusted_origin_is_rejected_everywhere(self):
        self.assertEqual(self.login(origin='https://evil.test').status_code, 403)
        self.login()
        for name in ('token_refresh', 'logout'):
            for origin in ('https://evil.test', 'null', None):
                with self.subTest(name=name, origin=origin):
                    self.assertEqual(self.post(name, origin=origin).status_code, 403)
        # The rejected logout did not revoke the session.
        self.assertEqual(self.post('token_refresh').status_code, 200)

    def test_refresh_rotates_cookie_and_revokes_the_old_token(self):
        old = self.login().cookies[settings.AUTH_REFRESH_COOKIE_NAME].value

        response = self.post('token_refresh')

        self.assertEqual(response.status_code, 200)
        self.assertEqual(set(response.json()), {'access'})
        self.assertNotEqual(response.cookies[settings.AUTH_REFRESH_COOKIE_NAME].value, old)
        replay = self.post('token_refresh', client=self.client_with_cookie(old))
        self.assertEqual(replay.status_code, 401)

    def test_refresh_without_valid_session_is_unauthorized(self):
        self.assertEqual(self.post('token_refresh').status_code, 401)
        garbage = self.client_with_cookie('not-a-token')
        self.assertEqual(self.post('token_refresh', client=garbage).status_code, 401)

    def test_refresh_is_unauthorized_after_user_is_deleted(self):
        self.login()
        self.user.delete()

        self.assertEqual(self.post('token_refresh').status_code, 401)

    def test_refresh_token_in_body_is_ignored(self):
        token = self.login().cookies[settings.AUTH_REFRESH_COOKIE_NAME].value

        response = self.post('token_refresh', {'refresh': token}, client=Client())

        self.assertEqual(response.status_code, 401)

    def test_logout_revokes_token_and_clears_cookie(self):
        token = self.login().cookies[settings.AUTH_REFRESH_COOKIE_NAME].value

        response = self.post('logout')

        self.assertEqual(response.status_code, 204)
        cookie = response.cookies[settings.AUTH_REFRESH_COOKIE_NAME]
        self.assertEqual((cookie.value, cookie['max-age'], cookie['path']), ('', 0, '/api/v1/auth/'))
        replay = self.post('token_refresh', client=self.client_with_cookie(token))
        self.assertEqual(replay.status_code, 401)

    def test_logout_without_session_succeeds(self):
        self.assertEqual(self.post('logout').status_code, 204)

    def test_cors_allows_credentials_for_trusted_origin(self):
        response = self.login()

        self.assertEqual(response.headers['Access-Control-Allow-Origin'], self.ORIGIN)
        self.assertEqual(response.headers['Access-Control-Allow-Credentials'], 'true')
