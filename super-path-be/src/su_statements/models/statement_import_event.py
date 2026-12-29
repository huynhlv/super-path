from typing import Any

from django.conf import settings
from django.db import models

from su_accounts.models.base import UUIDModel
from su_statements.constants.imports import ImportEventType
from su_statements.managers.statement_import_event import StatementImportEventQuerySet

from .statement_import import StatementImport


class StatementImportEvent(UUIDModel):
    """Append-only audit history. `details` never holds statement values."""

    Type = ImportEventType

    statement_import = models.ForeignKey(
        StatementImport, on_delete=models.CASCADE, related_name='events')
    type = models.CharField(max_length=20, choices=Type.choices)
    # Empty for events written by the worker.
    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='+')
    details = models.JSONField(default=dict)
    created_at = models.DateTimeField(auto_now_add=True)

    objects = StatementImportEventQuerySet.as_manager()

    class Meta:
        ordering = ['pk']
        indexes = [models.Index(fields=['-created_at', '-id'])]

    def save(self, *args: Any, **kwargs: Any) -> None:
        if self.pk is not None:
            raise TypeError('Audit events cannot be changed.')
        super().save(*args, **kwargs)
