from copy import deepcopy
from datetime import date
from typing import Any

from django.contrib.auth import get_user_model
from django.test import TestCase
from guardian.shortcuts import remove_perm
from rest_framework.test import APIClient

from su_accounts.models import MemberAccount, Transaction
from su_accounts.constants.permissions import VIEW_ACCOUNT

STARTING_POINT = '/api/v1/member/projections/starting-point/'
COMPARE = '/api/v1/member/projections/compare/'
INPUTS: dict[str, Any] = {
    'member': {
        'current_age': 40,
        'current_balance_cents': 100_000_00,
        'annual_salary_cents': 100_000_00,
        'annual_costs_cents': 500_00,
        'salary_growth_percent': '3.00',
        'inflation_percent': '2.50',
    },
    'scenarios': [
        {
            'name': name,
            'retirement_age': 67,
            'employer_rate_percent': '12.00',
            'salary_sacrifice_cents': sacrifice,
            'investment_return_percent': '6.00',
        }
        for name, sacrifice in (('Current plan', 0), ('Contribute more', 5_000_00))
    ],
}


class ProjectionApiTests(TestCase):
    def setUp(self) -> None:
        self.user = get_user_model().objects.create_user(username='sarah-synthetic')
        self.account = MemberAccount.objects.create(
            user=self.user,
            fund_name='Synthetic Super Fund',
            opening_balance_cents=125_000_00,
            closing_balance_cents=128_750_00,
            statement_period_start=date(2025, 1, 1),
            statement_period_end=date(2025, 6, 30),
        )
        self.client: APIClient = APIClient()
        self.client.force_authenticate(self.user)
        self.inputs = deepcopy(INPUTS)

    def calculate(self, **headers: str) -> Any:
        return self.client.post(COMPARE, self.inputs, format='json', headers=headers)

    def test_starting_point_comes_from_the_account(self) -> None:
        for category, cents in (('fee', -185_00), ('insurance', -420_00)):
            Transaction.objects.create(
                account=self.account, date=date(2025, 6, 1), category=category,
                description='Synthetic', amount_cents=cents)

        data = self.client.get(STARTING_POINT).json()

        self.assertEqual(data['current_balance_cents'], 128_750_00)
        self.assertEqual(data['balance_date'], '2025-06-30')
        self.assertEqual(data['annual_costs_cents'], 1_220_03)  # 605 x 365 / 181
        self.assertEqual(data['rules']['super_guarantee_percent'], '12.00')

    def test_scenarios_are_compared_with_the_first(self) -> None:
        response = self.calculate()

        self.assertEqual(response.status_code, 200)
        first, second = response.json()['scenarios']
        self.assertEqual([first['name'], second['name']], ['Current plan', 'Contribute more'])
        self.assertEqual(first['difference_today_cents'], 0)
        self.assertGreater(second['difference_today_cents'], 0)
        self.assertEqual(
            second['difference_today_cents'],
            second['final_balance_today_cents'] - first['final_balance_today_cents'])
        self.assertEqual(len(first['years']), 27)
        self.assertEqual(first['years'][-1]['closing_balance_cents'], first['final_balance_cents'])
        self.assertEqual(
            INPUTS['member']['current_balance_cents'] + sum(first['totals'].values()),
            first['final_balance_cents'])
        self.assertEqual(first['warnings'], [])

    def test_warnings_for_the_cap_and_early_retirement(self) -> None:
        current, extra = self.inputs['scenarios']
        current['salary_sacrifice_cents'] = 20_500_00  # Exactly at the cap.
        extra['salary_sacrifice_cents'] = 20_500_01
        extra['retirement_age'] = 59

        first, second = self.calculate().json()['scenarios']

        self.assertEqual(first['warnings'], [])
        self.assertEqual(
            [warning['code'] for warning in second['warnings']],
            ['over_concessional_cap', 'before_preservation_age'])
        self.assertIn('$32,500', second['warnings'][0]['message'])

    def test_invalid_values_are_named(self) -> None:
        cases: list[tuple[str, Any]] = [
            ('current_age', 14),
            ('current_age', None),
            ('current_balance_cents', -1),
            ('current_balance_cents', 10.5),
            ('annual_salary_cents', 'lots'),
            ('inflation_percent', '10.01'),
            ('inflation_percent', '2.555'),
            ('inflation_percent', 'NaN'),
        ]
        for field, value in cases:
            with self.subTest(field=field, value=value):
                self.inputs = deepcopy(INPUTS)
                self.inputs['member'][field] = value
                response = self.calculate()
                self.assertEqual(response.status_code, 400)
                self.assertEqual(list(response.json()['member']), [field])

    def test_scenario_errors_keep_their_position(self) -> None:
        self.inputs['scenarios'][1]['name'] = ' '
        response = self.calculate()

        self.assertEqual(response.status_code, 400)
        self.assertEqual(
            response.json()['scenarios'],
            {'1': {'name': ['Enter a name of up to 40 characters.']}})

    def test_retirement_must_be_after_the_current_age(self) -> None:
        self.inputs['scenarios'][1]['retirement_age'] = 40
        response = self.calculate()

        self.assertEqual(response.status_code, 400)
        self.assertEqual(
            response.json()['scenarios'],
            {'1': {'retirement_age': ['Retirement age must be above the current age.']}})

    def test_one_to_three_scenarios(self) -> None:
        for count, status in ((0, 400), (1, 200), (3, 200), (4, 400)):
            with self.subTest(count=count):
                self.inputs['scenarios'] = [INPUTS['scenarios'][0]] * count
                self.assertEqual(self.calculate().status_code, status)

    def test_messages_follow_the_language(self) -> None:
        self.inputs['member']['annual_salary_cents'] = -1

        for language, message in (
            ('en', 'Enter an amount from $0 to $10,000,000.'),
            ('vi', 'Hãy nhập số tiền từ $0 đến $10,000,000.'),
        ):
            response = self.calculate(**{'accept-language': language})
            self.assertEqual(response.json()['member']['annual_salary_cents'], [message])

    def test_access_follows_the_account(self) -> None:
        def statuses(client: APIClient) -> list[int]:
            return [
                client.get(STARTING_POINT).status_code,
                client.post(COMPARE, self.inputs, format='json').status_code,
            ]

        self.assertEqual(statuses(APIClient()), [401, 401])

        other = APIClient()
        other.force_authenticate(get_user_model().objects.create_user(username='no-account'))
        self.assertEqual(statuses(other), [404, 404])

        remove_perm(VIEW_ACCOUNT, self.user, self.account)
        client = APIClient()
        client.force_authenticate(get_user_model().objects.get(pk=self.user.pk))
        self.assertEqual(statuses(client), [403, 403])
