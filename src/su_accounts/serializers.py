from rest_framework import serializers

from .models import MemberAccount, Transaction


class TransactionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Transaction
        fields = ('uuid', 'date', 'category', 'description', 'amount_cents')
        read_only_fields = fields


class StatementPeriodSerializer(serializers.Serializer):
    start = serializers.DateField()
    end = serializers.DateField()


class AccountTotalsSerializer(serializers.Serializer):
    employer_contributions_cents = serializers.IntegerField()
    employee_contributions_cents = serializers.IntegerField()
    investment_earnings_cents = serializers.IntegerField()
    fees_cents = serializers.IntegerField()
    insurance_cents = serializers.IntegerField()


class AccountSummarySerializer(serializers.Serializer):
    uuid = serializers.UUIDField()
    fund_name = serializers.CharField()
    member_name = serializers.CharField()
    statement_period = StatementPeriodSerializer()
    opening_balance_cents = serializers.IntegerField()
    closing_balance_cents = serializers.IntegerField()
    totals = AccountTotalsSerializer()


class MemberAccountSerializer(serializers.ModelSerializer):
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

    def get_member_name(self, account):
        user = self.context['request'].user
        return user.get_full_name() or user.username

    def get_statement_period(self, account):
        return StatementPeriodSerializer({
            'start': account.statement_period_start,
            'end': account.statement_period_end,
        }).data

    def get_totals(self, account):
        return AccountTotalsSerializer(self.context['totals']).data
