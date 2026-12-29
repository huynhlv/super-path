from base64 import b64encode
from datetime import date, timedelta
from typing import Any

from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient

from su_accounts.models import MemberAccount, Transaction
from sucore.pagination import SuCursorPagination

URL = '/api/v1/member/transactions/'
PAGE = SuCursorPagination.page_size


class TransactionPagingTests(TestCase):
    def setUp(self) -> None:
        self.account = self.make_account('sarah-synthetic')
        self.client = APIClient()
        self.client.force_authenticate(self.account.user)

    def make_account(self, username: str) -> MemberAccount:
        return MemberAccount.objects.create(
            user=get_user_model().objects.create_user(username=username),
            fund_name='Synthetic Super Fund',
            opening_balance_cents=0,
            closing_balance_cents=0,
            statement_period_start=date(2025, 1, 1),
            statement_period_end=date(2025, 6, 30),
        )

    def add(
        self, count: int, *, days_apart: int = 1, category: str = 'fee',
        account: MemberAccount | None = None,
    ) -> None:
        Transaction.objects.bulk_create([
            Transaction(
                account=account or self.account, date=date(2025, 1, 1) + timedelta(number * days_apart),
                category=category, description='Synthetic', amount_cents=-100)
            for number in range(count)
        ])

    def get(self, **query: str) -> dict[str, Any]:
        response = self.client.get(URL, query)
        self.assertEqual(response.status_code, 200)
        data: dict[str, Any] = response.json()
        return data

    def all_pages(self, **query: str) -> list[list[str]]:
        page = self.get(**query)
        pages = [[row['uuid'] for row in page['results']]]
        while page['next']:
            page = self.get(**query, cursor=page['next'])
            pages.append([row['uuid'] for row in page['results']])
        return pages

    def expected(self, **filters: str) -> list[str]:
        rows = self.account.transactions.filter(**filters)
        return [str(uuid) for uuid in rows.values_list('uuid', flat=True)]

    def test_every_transaction_is_on_one_page(self) -> None:
        # A statement can hold many transactions with the same date.
        for days_apart in (1, 0):
            with self.subTest(days_apart=days_apart):
                Transaction.objects.all().delete()
                self.add(2 * PAGE + 3, days_apart=days_apart)

                pages = self.all_pages()

                self.assertEqual([len(page) for page in pages], [PAGE, PAGE, 3])
                self.assertEqual(sum(pages, []), self.expected())

    def test_previous_leads_back_to_the_first_page(self) -> None:
        self.add(PAGE + 5)
        first = self.get()
        last = self.get(cursor=first['next'])

        back = self.get(cursor=last['previous'])

        self.assertEqual(back['results'], first['results'])
        self.assertIsNone(back['previous'])

    def test_filters_apply_to_every_page(self) -> None:
        self.add(PAGE + 5)
        self.add(PAGE + 5, category='insurance')

        self.assertEqual(sum(self.all_pages(category='fee'), []), self.expected(category='fee'))

    def test_new_transactions_do_not_move_the_next_page(self) -> None:
        self.add(PAGE + 5)
        rows = self.expected()
        cursor = self.get()['next']
        Transaction.objects.create(
            account=self.account, date=date(2026, 1, 1), category='fee',
            description='Newer', amount_cents=-100)

        self.assertEqual(
            [row['uuid'] for row in self.get(cursor=cursor)['results']], rows[PAGE:])

    def test_a_cursor_does_not_reach_another_member(self) -> None:
        self.add(PAGE + 5)
        cursor = self.get()['next']
        other = self.make_account('other-synthetic')
        self.add(3, account=other)
        self.client = APIClient()
        self.client.force_authenticate(other.user)

        uuids = {row['uuid'] for row in self.get(cursor=cursor)['results']}

        self.assertEqual(uuids, {str(row.uuid) for row in other.transactions.all()})

    def test_invalid_cursors_are_refused(self) -> None:
        self.add(1)
        for cursor in ('x', b64encode(b'p=2025-02-30').decode(), b64encode(b'p=yesterday').decode()):
            with self.subTest(cursor=cursor):
                response = self.client.get(URL, {'cursor': cursor})
                self.assertEqual(response.status_code, 400)
                self.assertEqual(response.json()['detail'], 'Invalid cursor.')
