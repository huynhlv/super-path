from django.db import models

from su_accounts.managers.statement import StatementQuerySet

from .base import UUIDModel
from .member_account import MemberAccount


class Statement(UUIDModel):
    """What a member confirmed for one period. Never changed afterwards."""

    account = models.ForeignKey(MemberAccount, on_delete=models.CASCADE, related_name='statements')
    fund_name = models.CharField(max_length=200)
    period_start = models.DateField()
    period_end = models.DateField()
    opening_balance_cents = models.PositiveBigIntegerField()
    closing_balance_cents = models.PositiveBigIntegerField()
    employer_contributions_cents = models.BigIntegerField()
    employee_contributions_cents = models.BigIntegerField()
    investment_earnings_cents = models.BigIntegerField()
    fees_cents = models.BigIntegerField()
    insurance_cents = models.BigIntegerField()
    confirmed_at = models.DateTimeField(auto_now_add=True)

    objects = StatementQuerySet.as_manager()

    class Meta:
        ordering = ['-period_end']
