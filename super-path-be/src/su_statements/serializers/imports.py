from typing import Any, cast

from drf_spectacular.utils import extend_schema_field
from rest_framework import serializers

from su_accounts.constants.transactions import TransactionCategory
from su_statements.constants.statement_fields import (
    MAX_AMOUNT_CENTS,
    MAX_BALANCE_CENTS,
    MAX_TRANSACTIONS,
)
from su_statements.entities.statement_values import ExtractedValues, StatementValues
from su_statements.models import StatementImport, StatementImportEvent


class _AmountField(serializers.IntegerField):
    def __init__(self, limit: int = MAX_AMOUNT_CENTS) -> None:
        super().__init__(min_value=-limit, max_value=limit, allow_null=True)


class TransactionValuesSerializer(serializers.Serializer[Any]):
    date = serializers.DateField(allow_null=True)
    category = serializers.ChoiceField(choices=TransactionCategory.choices, allow_null=True)
    description = serializers.CharField(max_length=200, allow_blank=True)
    amount_cents = _AmountField()


class StatementValuesSerializer(serializers.Serializer[Any]):
    """Types and limits only. An unfinished review may contain nulls; whether it
    can be confirmed is decided by `validations.statement.find_issues`."""

    fund_name = serializers.CharField(max_length=200, allow_null=True, allow_blank=True)
    period_start = serializers.DateField(allow_null=True)
    period_end = serializers.DateField(allow_null=True)
    opening_balance_cents = _AmountField(MAX_BALANCE_CENTS)
    closing_balance_cents = _AmountField(MAX_BALANCE_CENTS)
    employer_contributions_cents = _AmountField()
    employee_contributions_cents = _AmountField()
    investment_earnings_cents = _AmountField()
    fees_cents = _AmountField()
    insurance_cents = _AmountField()
    # The stubs do not know the list arguments that many=True accepts.
    transactions = TransactionValuesSerializer(many=True, max_length=MAX_TRANSACTIONS)  # type: ignore[call-arg]

    def to_values(self) -> StatementValues:
        """The validated values in their stored form, with ISO dates."""
        return cast(StatementValues, StatementValuesSerializer(self.validated_data).data)


class ReviewSerializer(serializers.Serializer[Any]):
    revision = serializers.IntegerField(min_value=1)
    values = StatementValuesSerializer()

    def to_values(self) -> StatementValues:
        return cast(StatementValues, StatementValuesSerializer(self.validated_data['values']).data)


class ConfirmSerializer(serializers.Serializer[Any]):
    revision = serializers.IntegerField(min_value=1)
    acknowledged_warnings = serializers.ListField(
        child=serializers.CharField(max_length=100), max_length=4 * MAX_TRANSACTIONS)


class FailureSerializer(serializers.Serializer[Any]):
    code = serializers.CharField()
    message = serializers.CharField()


class IssueSerializer(serializers.Serializer[Any]):
    key = serializers.CharField()
    code = serializers.CharField()
    severity = serializers.ChoiceField(choices=['error', 'warning'])
    field = serializers.CharField(
        help_text='A statement field, or a path such as `transactions.3.date`.')
    message = serializers.CharField()


# Stored JSON, which has this shape once an import was read.


# It accepts type hints, but its annotation does not say so.
@extend_schema_field(ExtractedValues | None)  # type: ignore[arg-type]
class _ExtractedValuesField(serializers.JSONField):
    pass


@extend_schema_field(StatementValuesSerializer(allow_null=True))
class _StatementValuesField(serializers.JSONField):
    pass


class ImportSummarySerializer(serializers.ModelSerializer[StatementImport]):
    failure = serializers.SerializerMethodField()

    class Meta:
        model = StatementImport
        fields: tuple[str, ...] = (
            'uuid', 'status', 'original_filename', 'created_at', 'failure')
        read_only_fields = fields

    @extend_schema_field(FailureSerializer(allow_null=True))
    def get_failure(self, item: StatementImport) -> dict[str, str] | None:
        if not item.failure_code:
            return None
        return {'code': item.failure_code, 'message': str(item.get_failure_code_display())}


class ImportEventSerializer(serializers.ModelSerializer[StatementImportEvent]):
    label = serializers.CharField(source='get_type_display')  # type: ignore[assignment]
    by_member = serializers.SerializerMethodField()

    class Meta:
        model = StatementImportEvent
        fields: tuple[str, ...] = ('type', 'label', 'by_member', 'created_at')
        read_only_fields = fields

    def get_by_member(self, event: StatementImportEvent) -> bool:
        return event.actor_id is not None


class ImportDetailSerializer(ImportSummarySerializer):
    extracted = _ExtractedValuesField(source='extracted_values')
    normalised = _StatementValuesField(source='normalised_values')
    reviewed = _StatementValuesField(source='reviewed_values')
    issues = serializers.SerializerMethodField()
    events = ImportEventSerializer(many=True)

    class Meta(ImportSummarySerializer.Meta):
        fields = (
            *ImportSummarySerializer.Meta.fields,
            'revision', 'extracted', 'normalised', 'reviewed', 'issues', 'events',
        )
        read_only_fields = fields

    @extend_schema_field(IssueSerializer(many=True))
    def get_issues(self, item: StatementImport) -> Any:
        return self.context['issues']
