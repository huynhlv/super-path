"""Project a superannuation balance to retirement, one year at a time.

For each year, in this order:

    contributions = salary x employer rate + salary sacrifice
    tax           = contributions x contributions tax rate
    costs         = fees and insurance premiums, at most what is available
    flow          = contributions - tax - costs
    earnings      = (opening balance + flow / 2) x investment return
    closing       = opening balance + flow + earnings

Half of the flow earns a return because it arrives evenly through the year.
Salary and salary sacrifice then grow with salary growth, and costs with
inflation. Every amount is rounded half up to a whole cent when it is
calculated, so each year adds up exactly. No clock, randomness, floating point
or database is involved: the same inputs always give the same result.
"""
from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal

from .rules import CONTRIBUTIONS_TAX_PERCENT


@dataclass(frozen=True)
class Member:
    """What is the same in every scenario. Costs are entered as a positive amount."""

    current_age: int
    current_balance_cents: int
    annual_salary_cents: int
    annual_costs_cents: int
    salary_growth_percent: Decimal
    inflation_percent: Decimal


@dataclass(frozen=True)
class Scenario:
    name: str
    retirement_age: int
    employer_rate_percent: Decimal
    salary_sacrifice_cents: int
    investment_return_percent: Decimal


@dataclass(frozen=True)
class ProjectionYear:
    """Amounts are signed by their effect on the balance, so tax and costs are
    zero or negative. `age` is the member's age at the end of the year."""

    age: int
    opening_balance_cents: int
    employer_contributions_cents: int
    salary_sacrifice_cents: int
    contributions_tax_cents: int
    costs_cents: int
    investment_earnings_cents: int
    closing_balance_cents: int
    closing_balance_today_cents: int


def _round(cents: Decimal) -> int:
    return int(cents.quantize(Decimal(1), rounding=ROUND_HALF_UP))


def _share(cents: int | Decimal, percent: Decimal) -> int:
    return _round(cents * percent / 100)


def _grow(cents: int, percent: Decimal) -> int:
    return cents + _share(cents, percent)


def in_todays_dollars(cents: int, inflation_percent: Decimal, years: int) -> int:
    return _round(cents / (1 + inflation_percent / 100) ** years)


def project(member: Member, scenario: Scenario) -> list[ProjectionYear]:
    balance = member.current_balance_cents
    salary = member.annual_salary_cents
    sacrifice = scenario.salary_sacrifice_cents
    planned_costs = member.annual_costs_cents

    years = []
    for number in range(1, scenario.retirement_age - member.current_age + 1):
        employer = _share(salary, scenario.employer_rate_percent)
        tax = _share(employer + sacrifice, CONTRIBUTIONS_TAX_PERCENT)
        contributed = employer + sacrifice - tax
        # A balance cannot be overdrawn.
        costs = min(planned_costs, balance + contributed)
        flow = contributed - costs
        earnings = _share(balance + Decimal(flow) / 2, scenario.investment_return_percent)
        closing = balance + flow + earnings
        years.append(ProjectionYear(
            age=member.current_age + number,
            opening_balance_cents=balance,
            employer_contributions_cents=employer,
            salary_sacrifice_cents=sacrifice,
            contributions_tax_cents=-tax,
            costs_cents=-costs,
            investment_earnings_cents=earnings,
            closing_balance_cents=closing,
            closing_balance_today_cents=in_todays_dollars(
                closing, member.inflation_percent, number),
        ))
        balance = closing
        salary = _grow(salary, member.salary_growth_percent)
        sacrifice = _grow(sacrifice, member.salary_growth_percent)
        planned_costs = _grow(planned_costs, member.inflation_percent)
    return years
