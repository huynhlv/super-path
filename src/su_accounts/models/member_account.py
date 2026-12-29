from django.conf import settings
from django.db import models

from su_accounts.managers.member_account import MemberAccountQuerySet

from .base import UUIDModel


class MemberAccount(UUIDModel):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='member_account')
    fund_name = models.CharField(max_length=200)
    opening_balance_cents = models.PositiveBigIntegerField()
    closing_balance_cents = models.PositiveBigIntegerField()
    statement_period_start = models.DateField()
    statement_period_end = models.DateField()

    objects = MemberAccountQuerySet.as_manager()
