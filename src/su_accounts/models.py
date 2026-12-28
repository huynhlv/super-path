import uuid

from django.conf import settings
from django.db import models
from django.utils.translation import gettext_lazy as _


class UUIDModel(models.Model):
    uuid = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)

    class Meta:
        abstract = True


class MemberAccount(UUIDModel):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='member_account')
    fund_name = models.CharField(max_length=200)
    opening_balance_cents = models.PositiveBigIntegerField()
    closing_balance_cents = models.PositiveBigIntegerField()
    statement_period_start = models.DateField()
    statement_period_end = models.DateField()


class Statement(models.Model):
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

    class Meta:
        ordering = ['-period_end']


class Transaction(UUIDModel):
    class Category(models.TextChoices):
        EMPLOYER_CONTRIBUTION = 'employer_contribution', _('Employer contribution')
        EMPLOYEE_CONTRIBUTION = 'employee_contribution', _('Employee contribution')
        INVESTMENT_EARNING = 'investment_earning', _('Investment earning')
        FEE = 'fee', _('Fee')
        INSURANCE = 'insurance', _('Insurance premium')

    account = models.ForeignKey(MemberAccount, on_delete=models.CASCADE, related_name='transactions')
    # Empty for transactions that did not come from a statement import.
    statement = models.ForeignKey(
        Statement, on_delete=models.CASCADE, null=True, blank=True, related_name='transactions')
    date = models.DateField()
    category = models.CharField(max_length=32, choices=Category.choices)
    description = models.CharField(max_length=200)
    amount_cents = models.IntegerField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date', '-created_at']
