from django.contrib.auth.models import User
from django.utils.translation import gettext as _
from rest_framework.exceptions import NotFound

from su_accounts.models import MemberAccount
from su_accounts.services.accounts import get_account_totals, get_member_account
from su_projections.constants import rules
from su_projections.entities.projection import (
    Member,
    ProjectionRules,
    ProjectionWarning,
    ProjectionYear,
    Scenario,
    ScenarioResult,
    StartingPoint,
)

from .calculator import project

TOTALS = (
    'employer_contributions_cents',
    'salary_sacrifice_cents',
    'contributions_tax_cents',
    'costs_cents',
    'investment_earnings_cents',
)


def _require_account(user: User) -> MemberAccount:
    account = get_member_account(user)
    if account is None:
        raise NotFound(_('No member account is available.'))
    return account


def _annual_costs(account: MemberAccount) -> int:
    """Fees and insurance premiums of the current statement period, scaled to a
    year. Transactions record them as negative amounts."""
    totals = get_account_totals(account)
    costs = max(0, -(totals['fees_cents'] + totals['insurance_cents']))
    days = (account.statement_period_end - account.statement_period_start).days + 1
    if days <= 0:
        return 0
    return (costs * 365 * 2 + days) // (days * 2)  # Rounds half up.


def get_starting_point(user: User) -> StartingPoint:
    account = _require_account(user)
    return StartingPoint(
        current_balance_cents=account.closing_balance_cents,
        balance_date=account.statement_period_end,
        annual_costs_cents=_annual_costs(account),
        rules=ProjectionRules(
            financial_year=rules.FINANCIAL_YEAR,
            super_guarantee_percent=rules.SUPER_GUARANTEE_PERCENT,
            contributions_tax_percent=rules.CONTRIBUTIONS_TAX_PERCENT,
            concessional_cap_cents=rules.CONCESSIONAL_CAP_CENTS,
            preservation_age=rules.PRESERVATION_AGE,
        ),
    )


def _warnings(scenario: Scenario, first: ProjectionYear) -> list[ProjectionWarning]:
    warnings = []
    before_tax = first.employer_contributions_cents + first.salary_sacrifice_cents
    if before_tax > rules.CONCESSIONAL_CAP_CENTS:
        warnings.append(ProjectionWarning('over_concessional_cap', _(
            'Before-tax contributions are above the %(year)s concessional cap of $%(cap)s. '
            'The extra tax is not included, so this result is too high.',
        ) % {
            'year': rules.FINANCIAL_YEAR,
            'cap': f'{rules.CONCESSIONAL_CAP_CENTS // 100:,}',
        }))
    if scenario.retirement_age < rules.PRESERVATION_AGE:
        warnings.append(ProjectionWarning('before_preservation_age', _(
            'Superannuation can generally not be accessed before age %(age)s.',
        ) % {'age': rules.PRESERVATION_AGE}))
    return warnings


def compare_scenarios(
    user: User, member: Member, scenarios: list[Scenario],
) -> list[ScenarioResult]:
    """Project each scenario and compare it with the first one."""
    _require_account(user)
    results: list[ScenarioResult] = []
    for scenario in scenarios:
        years = project(member, scenario)
        final = years[-1]
        today = final.closing_balance_today_cents
        baseline = results[0].final_balance_today_cents if results else today
        results.append(ScenarioResult(
            name=scenario.name,
            retirement_age=scenario.retirement_age,
            final_balance_cents=final.closing_balance_cents,
            final_balance_today_cents=today,
            difference_today_cents=today - baseline,
            totals={name: sum(getattr(year, name) for year in years) for name in TOTALS},
            warnings=_warnings(scenario, years[0]),
            years=years,
        ))
    return results
