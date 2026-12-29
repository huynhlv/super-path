from datetime import date
from typing import TYPE_CHECKING

from django.db import models

if TYPE_CHECKING:
    from su_accounts.models import Transaction


class TransactionQuerySet(models.QuerySet['Transaction']):
    def in_period(self, start: date, end: date) -> 'TransactionQuerySet':
        return self.filter(date__range=(start, end))
