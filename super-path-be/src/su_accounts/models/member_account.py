from datetime import date

from django.conf import settings
from django.db import models

from su_accounts.managers.member_account import MemberAccountQuerySet

from .base import UUIDModel


class MemberAccount(UUIDModel):
    """Balances and period are those of the newest confirmed statement. A new
    account has none yet: no fund, no period and zero balances."""

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='member_account')
    fund_name = models.CharField(max_length=200, blank=True, default='')
    opening_balance_cents = models.PositiveBigIntegerField(default=0)
    closing_balance_cents = models.PositiveBigIntegerField(default=0)
    statement_period_start = models.DateField(null=True, blank=True)
    statement_period_end = models.DateField(null=True, blank=True)

    objects = MemberAccountQuerySet.as_manager()

    class Meta:
        constraints = [
            models.CheckConstraint(
                name='account_period_is_whole',
                condition=models.Q(statement_period_start__isnull=True, statement_period_end__isnull=True)
                | models.Q(statement_period_start__isnull=False, statement_period_end__isnull=False),
            ),
        ]

    @property
    def statement_period(self) -> tuple[date, date] | None:
        """First and last day, or None before the first statement."""
        if self.statement_period_start is None or self.statement_period_end is None:
            return None
        return self.statement_period_start, self.statement_period_end
