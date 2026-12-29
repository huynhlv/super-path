from dataclasses import replace
from decimal import Decimal
from unittest import TestCase

from su_projections.entities.projection import Member, Scenario
from su_projections.services.calculator import in_todays_dollars, project

MEMBER = Member(
    current_age=40,
    current_balance_cents=100_000_00,
    annual_salary_cents=100_000_00,
    annual_costs_cents=500_00,
    salary_growth_percent=Decimal('3'),
    inflation_percent=Decimal('2.5'),
)
SCENARIO = Scenario(
    name='Synthetic',
    retirement_age=42,
    employer_rate_percent=Decimal('12'),
    salary_sacrifice_cents=0,
    investment_return_percent=Decimal('6'),
)


class CalculatorTests(TestCase):
    def test_two_years_match_a_calculation_by_hand(self) -> None:
        first, second = project(MEMBER, SCENARIO)

        # 12,000 - 1,800 tax - 500 costs = 9,700; (100,000 + 4,850) x 6% = 6,291
        self.assertEqual(first.age, 41)
        self.assertEqual(first.employer_contributions_cents, 12_000_00)
        self.assertEqual(first.contributions_tax_cents, -1_800_00)
        self.assertEqual(first.costs_cents, -500_00)
        self.assertEqual(first.investment_earnings_cents, 6_291_00)
        self.assertEqual(first.closing_balance_cents, 115_991_00)
        self.assertEqual(first.closing_balance_today_cents, 113_161_95)
        # 12,360 - 1,854 - 512.50 = 9,993.50; (115,991 + 4,996.75) x 6% = 7,259.265
        self.assertEqual(second.costs_cents, -512_50)
        self.assertEqual(second.investment_earnings_cents, 7_259_27)
        self.assertEqual(second.closing_balance_cents, 133_243_77)

    def test_every_year_adds_up_and_follows_the_last(self) -> None:
        scenario = replace(
            SCENARIO, retirement_age=75, salary_sacrifice_cents=3_333_33,
            investment_return_percent=Decimal('7.35'))
        years = project(MEMBER, scenario)

        self.assertEqual(len(years), 35)
        balance = MEMBER.current_balance_cents
        for year in years:
            self.assertEqual(year.opening_balance_cents, balance)
            balance += (
                year.employer_contributions_cents + year.salary_sacrifice_cents
                + year.contributions_tax_cents + year.costs_cents
                + year.investment_earnings_cents
            )
            self.assertEqual(year.closing_balance_cents, balance)

    def test_the_same_inputs_give_the_same_result(self) -> None:
        self.assertEqual(project(MEMBER, SCENARIO), project(MEMBER, SCENARIO))

    def test_salary_sacrifice_is_taxed_and_grows_with_salary(self) -> None:
        first, second = project(MEMBER, replace(SCENARIO, salary_sacrifice_cents=1_000_00))

        self.assertEqual(first.contributions_tax_cents, -1_950_00)
        self.assertEqual(second.salary_sacrifice_cents, 1_030_00)

    def test_costs_never_overdraw_the_balance(self) -> None:
        member = replace(MEMBER, current_balance_cents=100_00, annual_salary_cents=0)
        years = project(member, SCENARIO)

        # The $100 is spent evenly through year one, so half of it earns 6%: $3.
        self.assertEqual([year.costs_cents for year in years], [-100_00, -3_00])
        self.assertEqual([year.closing_balance_cents for year in years], [3_00, 9])

    def test_half_cents_round_up(self) -> None:
        member = replace(
            MEMBER, current_balance_cents=50, annual_salary_cents=0, annual_costs_cents=0)
        year = project(member, replace(SCENARIO, investment_return_percent=Decimal('1')))[0]

        self.assertEqual(year.investment_earnings_cents, 1)

    def test_no_inflation_leaves_the_balance_unchanged(self) -> None:
        self.assertEqual(in_todays_dollars(123_45, Decimal(0), 30), 123_45)
        self.assertEqual(in_todays_dollars(121_00, Decimal(10), 2), 100_00)
