from django.core.files.storage import Storage, storages
from django.db import models
from django.db.models import Q

from su_accounts.models import MemberAccount, Statement
from su_accounts.models.base import UUIDModel
from su_statements.constants.imports import ImportFailureCode, ImportStatus
from su_statements.managers.statement_import import StatementImportQuerySet


def statement_storage() -> Storage:
    """Private storage, outside anything the web server hands out."""
    return storages['statements']


class StatementImport(UUIDModel):
    Status = ImportStatus
    FailureCode = ImportFailureCode

    account = models.ForeignKey(
        MemberAccount, on_delete=models.CASCADE, related_name='statement_imports')
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.QUEUED)
    failure_code = models.CharField(max_length=20, choices=FailureCode.choices, blank=True)

    file = models.FileField(storage=statement_storage, max_length=200, blank=True)
    original_filename = models.CharField(max_length=200)
    size_bytes = models.PositiveIntegerField()
    sha256 = models.CharField(max_length=64)

    # Also identifies the attempt, so a worker that was given up on cannot
    # write its late result.
    attempts = models.PositiveIntegerField(default=0)
    processing_started_at = models.DateTimeField(null=True, blank=True)

    # Written once by extraction and never changed afterwards.
    raw_text = models.TextField(blank=True)
    extracted_values = models.JSONField(null=True, blank=True)
    normalised_values = models.JSONField(null=True, blank=True)

    # The member's working copy. The confirmed values are the `statement` row.
    reviewed_values = models.JSONField(null=True, blank=True)
    revision = models.PositiveIntegerField(default=0)
    statement = models.OneToOneField(
        Statement, on_delete=models.RESTRICT, null=True, blank=True, related_name='source_import')

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = StatementImportQuerySet.as_manager()

    class Meta:
        ordering = ['-created_at', '-pk']
        indexes = [models.Index(fields=['status', 'created_at'])]
        permissions = [
            ('monitor_imports', 'Can see the status of every import, without member data'),
            ('view_import_audit', 'Can see the audit history of every import'),
        ]
        constraints = [
            models.UniqueConstraint(
                fields=['account', 'sha256'],
                condition=~Q(status='discarded'),
                name='one_open_import_per_file',
            ),
            models.CheckConstraint(
                condition=(
                    Q(status='confirmed', statement__isnull=False)
                    | (~Q(status='confirmed') & Q(statement__isnull=True))
                ),
                name='confirmed_import_has_statement',
            ),
        ]
