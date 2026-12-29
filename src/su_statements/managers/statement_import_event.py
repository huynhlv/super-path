from typing import TYPE_CHECKING

from django.db import models

if TYPE_CHECKING:
    from su_statements.models import StatementImportEvent


class StatementImportEventQuerySet(models.QuerySet['StatementImportEvent']):
    def newest_first(self) -> 'StatementImportEventQuerySet':
        return self.order_by('-created_at', '-pk')
