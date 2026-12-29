from collections.abc import Iterable
from datetime import datetime
from typing import TYPE_CHECKING

from django.db import models

from su_statements.constants.imports import ImportStatus

if TYPE_CHECKING:
    from su_statements.models import StatementImport


class StatementImportQuerySet(models.QuerySet['StatementImport']):
    def with_status(self, statuses: Iterable[str]) -> 'StatementImportQuerySet':
        return self.filter(status__in=statuses)

    def queued(self) -> 'StatementImportQuerySet':
        return self.filter(status=ImportStatus.QUEUED)

    def processing(self) -> 'StatementImportQuerySet':
        return self.filter(status=ImportStatus.PROCESSING)

    def failed(self) -> 'StatementImportQuerySet':
        return self.filter(status=ImportStatus.FAILED)

    def not_discarded(self) -> 'StatementImportQuerySet':
        return self.exclude(status=ImportStatus.DISCARDED)

    def stale(self, cutoff: datetime) -> 'StatementImportQuerySet':
        """Still processing, but started before the cutoff."""
        return self.processing().filter(processing_started_at__lt=cutoff)

    def without_content(self) -> 'StatementImportQuerySet':
        """Leave out the large columns, which lists do not show."""
        return self.defer('raw_text', 'extracted_values', 'normalised_values', 'reviewed_values')
