from dataclasses import dataclass
from datetime import date
from decimal import Decimal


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


@dataclass(frozen=True)
class ProjectionWarning:
    code: str
    message: str


@dataclass(frozen=True)
class ScenarioResult:
    """The API returns these fields as they are, so renaming one changes the
    response. `difference_today_cents` is measured from the first scenario."""

    name: str
    retirement_age: int
    final_balance_cents: int
    final_balance_today_cents: int
    difference_today_cents: int
    totals: dict[str, int]
    warnings: list[ProjectionWarning]
    years: list[ProjectionYear]


@dataclass(frozen=True)
class ProjectionRules:
    financial_year: str
    super_guarantee_percent: Decimal
    contributions_tax_percent: Decimal
    concessional_cap_cents: int
    preservation_age: int


@dataclass(frozen=True)
class StartingPoint:
    """Suggested inputs from the member's account, and the rates in use."""

    current_balance_cents: int
    balance_date: date
    annual_costs_cents: int
    rules: ProjectionRules
