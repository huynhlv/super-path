from datetime import date
from secrets import token_urlsafe
from typing import Any
from unittest.mock import patch

from django.conf import settings
from django.contrib.auth.models import User
from django.urls import reverse
from rest_framework.test import APIClient

from su_accounts.models import MemberAccount
from su_auth.models import AuthSession
from su_statements.tests.test_imports import ImportTestCase

PASSWORD = token_urlsafe()


class RegistrationTests(ImportTestCase):
    def register(self, **changes: Any) -> Any:
        return APIClient().post(
            reverse('auth-register'),
            {'username': 'new-member', 'password': PASSWORD, **changes},
            format='json',
        )

    def signed_in(self, response: Any) -> APIClient:
        client = APIClient()
        client.credentials(HTTP_AUTHORIZATION=f"Bearer {response.json()['access']}")
        return client

    def test_a_new_member_is_signed_in_with_an_empty_account(self) -> None:
        response = self.register()

        self.assertEqual(response.status_code, 201)
        self.assertEqual(set(response.json()), {'access'})
        self.assertTrue(response.cookies[settings.AUTH_REFRESH_COOKIE_NAME]['httponly'])
        client = self.signed_in(response)
        account = client.get('/api/v1/member/account/').json()
        self.assertEqual(account['member_name'], 'new-member')
        self.assertIsNone(account['statement_period'])
        self.assertEqual((account['fund_name'], account['closing_balance_cents']), ('', 0))
        self.assertEqual(set(account['totals'].values()), {0})
        start = client.get('/api/v1/member/projections/starting-point/').json()
        self.assertEqual((start['balance_date'], start['annual_costs_cents']), (None, 0))
        self.assertEqual(client.get('/api/v1/me/').json(), {
            'has_member_account': True, 'can_monitor_imports': False, 'can_view_import_audit': False,
        })
        user = User.objects.get(username='new-member')
        self.assertFalse(user.is_staff or user.is_superuser)

    def test_a_new_member_can_sign_in_again(self) -> None:
        self.register()

        response = APIClient().post(
            reverse('auth-login'), {'username': 'new-member', 'password': PASSWORD}, format='json')

        self.assertEqual(response.status_code, 200)

    def test_the_first_statement_fills_the_account(self) -> None:
        self.client = self.signed_in(self.register())

        data = self.ready()
        self.assertEqual(data['issues'], [])
        self.assertEqual(self.confirm(data).status_code, 200)

        account = MemberAccount.objects.get(user__username='new-member')
        self.assertEqual(account.fund_name, 'Synthetic Super Fund')
        self.assertEqual(account.statement_period, (date(2025, 7, 1), date(2025, 12, 31)))
        self.assertEqual(account.closing_balance_cents, 13977545)

    def test_invalid_values_are_refused(self) -> None:
        cases: list[tuple[str, dict[str, Any]]] = [
            ('username', {'username': ''}),
            ('username', {'username': 'two words'}),
            ('username', {'username': 'nguyễn'}),
            ('username', {'username': 'x' * 151}),
            ('username', {'username': self.user.username}),
            ('username', {'username': self.user.username.upper()}),
            ('password', {'password': ''}),
            ('password', {'password': 'short'}),
            ('password', {'password': 'password'}),
            ('password', {'password': '8302957163'}),
            ('password', {'password': 'new-member1'}),
        ]
        for field, changes in cases:
            with self.subTest(changes=changes):
                response = self.register(**changes)

                self.assertEqual(response.status_code, 400)
                self.assertEqual(set(response.json()), {field})
        self.assertEqual(User.objects.count(), 1)

    def test_a_username_taken_at_the_same_moment_is_refused(self) -> None:
        with patch('su_auth.repositories.users.username_is_taken', return_value=False):
            response = self.register(username=self.user.username)

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json(), {'username': ['This username is already taken.']})

    def test_nothing_is_kept_when_the_account_cannot_be_opened(self) -> None:
        with (
            patch('su_auth.services.registration.open_account', side_effect=RuntimeError),
            self.assertRaises(RuntimeError),
        ):
            self.register()

        self.assertFalse(User.objects.filter(username='new-member').exists())
        self.assertFalse(AuthSession.objects.exists())

    def test_privileges_cannot_be_requested(self) -> None:
        self.register(is_staff=True, is_superuser=True, groups=['Import administrator'])

        user = User.objects.get(username='new-member')
        self.assertFalse(user.is_staff or user.is_superuser or user.groups.exists())

    def test_an_untrusted_origin_is_refused(self) -> None:
        response = APIClient().post(
            reverse('auth-register'), {'username': 'new-member', 'password': PASSWORD},
            format='json', headers={'Origin': 'https://evil.test'},
        )

        self.assertEqual(response.status_code, 403)

    def test_a_new_member_cannot_read_another_members_import(self) -> None:
        other = self.upload().json()['uuid']

        response = self.signed_in(self.register()).get(f'/api/v1/member/imports/{other}/')

        self.assertEqual(response.status_code, 404)

    def test_errors_are_translated(self) -> None:
        response = APIClient().post(
            reverse('auth-register'), {'username': 'hai từ', 'password': PASSWORD},
            format='json', headers={'Accept-Language': 'vi'},
        )

        self.assertEqual(
            response.json()['username'], ['Chỉ dùng chữ cái không dấu, chữ số và @ . + - _'])
