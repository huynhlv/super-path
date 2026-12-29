from typing import Any

from django.contrib.auth.models import User
from drf_spectacular.utils import extend_schema_field
from rest_framework import serializers

from su_accounts.models import MemberAccount


class StatementPeriodSerializer(serializers.Serializer[dict[str, Any]]):
    start = serializers.DateField()
    end = serializers.DateField()


class AccountTotalsSerializer(serializers.Serializer[dict[str, Any]]):
    employer_contributions_cents = serializers.IntegerField()
    employee_contributions_cents = serializers.IntegerField()
    investment_earnings_cents = serializers.IntegerField()
    fees_cents = serializers.IntegerField()
    insurance_cents = serializers.IntegerField()


class AccountSummarySerializer(serializers.Serializer[dict[str, Any]]):
    uuid = serializers.UUIDField()
    fund_name = serializers.CharField()
    member_name = serializers.CharField()
    statement_period = StatementPeriodSerializer()
    opening_balance_cents = serializers.IntegerField()
    closing_balance_cents = serializers.IntegerField()
    totals = AccountTotalsSerializer()


class MemberAccountSerializer(serializers.ModelSerializer[MemberAccount]):
    member_name = serializers.SerializerMethodField()
    statement_period = serializers.SerializerMethodField()
    totals = serializers.SerializerMethodField()

    class Meta:
        model = MemberAccount
        fields = (
            'uuid',
            'fund_name',
            'member_name',
            'statement_period',
            'opening_balance_cents',
            'closing_balance_cents',
            'totals',
        )
        read_only_fields = fields

    def get_member_name(self, account: MemberAccount) -> str:
        user: User = self.context['request'].user
        return user.get_full_name() or user.username

    @extend_schema_field(StatementPeriodSerializer(allow_null=True))
    def get_statement_period(self, account: MemberAccount) -> dict[str, Any] | None:
        """Null until the first statement is confirmed."""
        period = account.statement_period
        if period is None:
            return None
        return StatementPeriodSerializer({
            'start': period[0],
            'end': period[1],
        }).data

    @extend_schema_field(AccountTotalsSerializer)
    def get_totals(self, account: MemberAccount) -> dict[str, Any]:
        return AccountTotalsSerializer(self.context['totals']).data
