from datetime import date
from importlib import import_module

from django.apps import apps
from django.contrib.auth import get_user_model
from django.test import TestCase
from guardian.shortcuts import remove_perm
from rest_framework.test import APIClient

from su_accounts.constants.permissions import VIEW_ACCOUNT
from su_accounts.models import MemberAccount, Transaction


class MemberAccountApiTests(TestCase):
    def setUp(self) -> None:
        self.user = get_user_model().objects.create_user(
            username='sarah-synthetic',
            password='Synthetic-Password-123',
            first_name='Sarah',
            last_name='Member',
        )
        self.account = MemberAccount.objects.create(
            user=self.user,
            fund_name='Synthetic Super Fund',
            opening_balance_cents=12500000,
            closing_balance_cents=12875000,
            statement_period_start=date(2025, 1, 1),
            statement_period_end=date(2025, 6, 30),
        )
        self.transaction = Transaction.objects.create(
            account=self.account,
            date=date(2025, 2, 15),
            category=Transaction.Category.EMPLOYER_CONTRIBUTION,
            description='Employer contribution',
            amount_cents=250000,
        )
        self.client = APIClient()
        token = self.client.post('/api/v1/auth/login/', {'username': 'sarah-synthetic', 'password': 'Synthetic-Password-123'}).json()['access']
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')

    def test_member_can_read_own_account_summary(self) -> None:
        response = self.client.get('/api/v1/member/account/')

        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['fund_name'], 'Synthetic Super Fund')
        self.assertEqual(data['closing_balance_cents'], 12875000)
        self.assertEqual(data['totals']['employer_contributions_cents'], 250000)
        self.assertEqual(data['uuid'], str(self.account.uuid))
        self.assertNotIn('id', data)

    def test_member_cannot_read_account_without_authentication(self) -> None:
        anonymous = APIClient()

        response = anonymous.get('/api/v1/member/account/')

        self.assertEqual(response.status_code, 401)

    def test_transaction_category_filter_is_validated(self) -> None:
        response = self.client.get('/api/v1/member/transactions/?category=invalid')

        self.assertEqual(response.status_code, 400)

    def test_transaction_date_filters_are_validated(self) -> None:
        for name in ('start', 'end'):
            for value in ('yesterday', '2025-02-30'):
                with self.subTest(name=name, value=value):
                    response = self.client.get(f'/api/v1/member/transactions/?{name}={value}')

                    self.assertEqual(response.status_code, 400)
                    self.assertEqual(response.json()['detail'], f'Invalid {name} date.')

    def test_member_can_filter_transactions(self) -> None:
        response = self.client.get('/api/v1/member/transactions/?category=employer_contribution&start=2025-02-01&end=2025-02-28')

        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['next'], None)
        self.assertEqual(data['previous'], None)
        self.assertEqual([row['uuid'] for row in data['results']], [str(self.transaction.uuid)])
        self.assertNotIn('id', data['results'][0])

    def test_all_account_models_receive_uuids(self) -> None:
        self.assertIsNotNone(self.account.uuid)
        self.assertIsNotNone(self.transaction.uuid)

    def test_member_with_no_account_gets_empty_account_response(self) -> None:
        other = get_user_model().objects.create_user(username='no-account', password='Synthetic-Password-123')
        token = self.client.post('/api/v1/auth/login/', {'username': 'no-account', 'password': 'Synthetic-Password-123'}).json()['access']
        client = APIClient()
        client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')

        response = client.get('/api/v1/member/account/')

        self.assertEqual(response.status_code, 404)

    def test_error_messages_follow_accept_language_header(self) -> None:
        response = self.client.get('/api/v1/member/transactions/?category=invalid', HTTP_ACCEPT_LANGUAGE='vi')

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json()['detail'], 'Danh mục không hợp lệ.')

    def test_no_account_error_is_translated(self) -> None:
        get_user_model().objects.create_user(username='no-account', password='Synthetic-Password-123')
        token = self.client.post('/api/v1/auth/login/', {'username': 'no-account', 'password': 'Synthetic-Password-123'}).json()['access']
        client = APIClient()
        client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')

        response = client.get('/api/v1/member/account/', HTTP_ACCEPT_LANGUAGE='vi')

        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.json()['detail'], 'Không có tài khoản thành viên khả dụng.')

    def test_member_without_the_object_permission_is_forbidden(self) -> None:
        remove_perm(VIEW_ACCOUNT, self.user, self.account)

        for path in ('account', 'transactions'):
            with self.subTest(path=path):
                self.assertEqual(self.client.get(f'/api/v1/member/{path}/').status_code, 403)

    def test_migration_grants_access_to_existing_members(self) -> None:
        remove_perm(VIEW_ACCOUNT, self.user, self.account)

        import_module('su_accounts.migrations.0002_grant_owner_access').grant_owner_access(apps, None)

        self.assertEqual(self.client.get('/api/v1/member/account/').status_code, 200)
