from django.db import models

from su_accounts.constants.transactions import TransactionCategory
from su_accounts.managers.transaction import TransactionQuerySet

from .base import UUIDModel
from .member_account import MemberAccount
from .statement import Statement


class Transaction(UUIDModel):
    Category = TransactionCategory

    account = models.ForeignKey(MemberAccount, on_delete=models.CASCADE, related_name='transactions')
    # Empty for transactions that did not come from a statement import.
    statement = models.ForeignKey(
        Statement, on_delete=models.CASCADE, null=True, blank=True, related_name='transactions')
    date = models.DateField()
    category = models.CharField(max_length=32, choices=Category.choices)
    description = models.CharField(max_length=200)
    amount_cents = models.IntegerField()
    created_at = models.DateTimeField(auto_now_add=True)

    objects = TransactionQuerySet.as_manager()

    class Meta:
        ordering = ['-date', '-created_at', '-pk']
