from datetime import date
from typing import TYPE_CHECKING

from django.db import models

if TYPE_CHECKING:
    from su_accounts.models import Statement


class StatementQuerySet(models.QuerySet['Statement']):
    def overlapping(self, start: date, end: date) -> 'StatementQuerySet':
        return self.filter(period_start__lte=end, period_end__gte=start)
