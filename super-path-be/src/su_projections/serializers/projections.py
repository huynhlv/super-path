from decimal import Decimal
from typing import Any

from django.utils.text import format_lazy
from django.utils.translation import gettext as _
from django.utils.translation import gettext_lazy
from rest_framework import serializers

from su_projections.constants.limits import (
    MAX_AGE,
    MAX_ANNUAL_CENTS,
    MAX_BALANCE_CENTS,
    MAX_SCENARIOS,
    MIN_AGE,
)
from su_projections.entities.projection import Member, Scenario


def _one_message(message: Any, **values: Any) -> dict[str, Any]:
    """Say what is accepted, whatever was wrong with the value."""
    codes = (
        'required', 'null', 'invalid', 'min_value', 'max_value', 'max_string_length',
        'max_digits', 'max_decimal_places', 'max_whole_digits',
    )
    # Formatted lazily, so that the text follows each request's language.
    return dict.fromkeys(codes, format_lazy(message, **values))


class _MoneyField(serializers.IntegerField):
    """Zero or more integer cents."""

    def __init__(self, limit: int = MAX_ANNUAL_CENTS) -> None:
        super().__init__(min_value=0, max_value=limit, error_messages=_one_message(
            gettext_lazy('Enter an amount from $0 to ${limit}.'), limit=f'{limit // 100:,}'))


class _PercentField(serializers.DecimalField):
    def __init__(self, limit: int) -> None:
        super().__init__(
            max_digits=5, decimal_places=2, min_value=Decimal(0), max_value=Decimal(limit),
            error_messages=_one_message(
                gettext_lazy('Enter a percentage from 0 to {limit}, with up to 2 decimal places.'),
                limit=limit))


class _AgeField(serializers.IntegerField):
    def __init__(self, low: int, high: int) -> None:
        super().__init__(min_value=low, max_value=high, error_messages=_one_message(
            gettext_lazy('Enter a whole number from {low} to {high}.'), low=low, high=high))


class MemberSerializer(serializers.Serializer[Any]):
    current_age = _AgeField(MIN_AGE, MAX_AGE - 1)
    current_balance_cents = _MoneyField(MAX_BALANCE_CENTS)
    annual_salary_cents = _MoneyField()
    annual_costs_cents = _MoneyField()
    salary_growth_percent = _PercentField(10)
    inflation_percent = _PercentField(10)


class ScenarioSerializer(serializers.Serializer[Any]):
    name = serializers.CharField(max_length=40, error_messages=dict.fromkeys(
        ('required', 'null', 'invalid', 'blank', 'max_length'),
        gettext_lazy('Enter a name of up to 40 characters.')))
    retirement_age = _AgeField(MIN_AGE + 1, MAX_AGE)
    employer_rate_percent = _PercentField(30)
    salary_sacrifice_cents = _MoneyField()
    investment_return_percent = _PercentField(15)


class ProjectionSerializer(serializers.Serializer[Any]):
    member = MemberSerializer()
    # The stubs do not know the list arguments that many=True accepts.
    scenarios = ScenarioSerializer(many=True, allow_empty=False, max_length=MAX_SCENARIOS)  # type: ignore[call-arg]

    def validate(self, attrs: dict[str, Any]) -> dict[str, Any]:
        age = attrs['member']['current_age']
        # Keyed by position, like the errors DRF reports for a list.
        errors = {
            index: {'retirement_age': [_('Retirement age must be above the current age.')]}
            for index, scenario in enumerate(attrs['scenarios'])
            if scenario['retirement_age'] <= age
        }
        if errors:
            raise serializers.ValidationError({'scenarios': errors})
        return attrs

    def to_inputs(self) -> tuple[Member, list[Scenario]]:
        data = self.validated_data
        return Member(**data['member']), [Scenario(**item) for item in data['scenarios']]


class RulesSerializer(serializers.Serializer[Any]):
    financial_year = serializers.CharField()
    super_guarantee_percent = serializers.DecimalField(max_digits=5, decimal_places=2)
    contributions_tax_percent = serializers.DecimalField(max_digits=5, decimal_places=2)
    concessional_cap_cents = serializers.IntegerField()
    preservation_age = serializers.IntegerField()


class StartingPointSerializer(serializers.Serializer[Any]):
    current_balance_cents = serializers.IntegerField()
    balance_date = serializers.DateField(
        allow_null=True, help_text='Null until the first statement is confirmed.')
    annual_costs_cents = serializers.IntegerField()
    rules = RulesSerializer()


class ProjectionTotalsSerializer(serializers.Serializer[Any]):
    """Signed by their effect on the balance, so tax and costs are negative."""

    employer_contributions_cents = serializers.IntegerField()
    salary_sacrifice_cents = serializers.IntegerField()
    contributions_tax_cents = serializers.IntegerField()
    costs_cents = serializers.IntegerField()
    investment_earnings_cents = serializers.IntegerField()


class ProjectionYearSerializer(ProjectionTotalsSerializer):
    age = serializers.IntegerField()
    opening_balance_cents = serializers.IntegerField()
    closing_balance_cents = serializers.IntegerField()
    closing_balance_today_cents = serializers.IntegerField()


class ProjectionWarningSerializer(serializers.Serializer[Any]):
    code = serializers.CharField()
    message = serializers.CharField()


class ScenarioResultSerializer(serializers.Serializer[Any]):
    name = serializers.CharField()
    retirement_age = serializers.IntegerField()
    final_balance_cents = serializers.IntegerField()
    final_balance_today_cents = serializers.IntegerField()
    difference_today_cents = serializers.IntegerField(help_text='Compared with the first scenario.')
    totals = ProjectionTotalsSerializer()
    warnings = ProjectionWarningSerializer(many=True)
    years = ProjectionYearSerializer(many=True)


class ComparisonSerializer(serializers.Serializer[Any]):
    scenarios = ScenarioResultSerializer(many=True)
