from typing import Any

from django.conf import settings
from django.core.files.storage import Storage, storages
from django.db import models
from django.db.models import Q
from django.utils.translation import gettext_lazy as _

from su_accounts.models import MemberAccount, Statement


def statement_storage() -> Storage:
    """Private storage, outside anything the web server hands out."""
    return storages['statements']


class StatementImport(models.Model):
    class Status(models.TextChoices):
        QUEUED = 'queued', _('Queued')
        PROCESSING = 'processing', _('Processing')
        REVIEW_REQUIRED = 'review_required', _('Review required')
        CONFIRMED = 'confirmed', _('Confirmed')
        FAILED = 'failed', _('Failed')
        DISCARDED = 'discarded', _('Discarded')

    class FailureCode(models.TextChoices):
        ENCRYPTED = 'encrypted', _(
            'This PDF is password protected. Upload a copy without a password.')
        UNREADABLE = 'unreadable', _(
            'This file could not be read as a PDF. Download the statement again and upload the new copy.')
        NO_TEXT = 'no_text', _(
            'This PDF has no readable text. It may be a scan. Upload the original PDF from your fund.')
        NOT_A_STATEMENT = 'not_a_statement', _(
            'No superannuation statement details were found in this PDF. Check that it is the right file.')
        TOO_MANY_PAGES = 'too_many_pages', _('This PDF is too long to be processed.')
        TIMEOUT = 'timeout', _('Reading this PDF took too long. Try again.')
        INTERRUPTED = 'interrupted', _('Processing was interrupted. Try again.')
        INTERNAL = 'internal', _('Something went wrong while processing this PDF. Try again.')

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


class StatementImportEvent(models.Model):
    """Append-only audit history. `details` never holds statement values."""

    class Type(models.TextChoices):
        UPLOADED = 'uploaded', _('Uploaded')
        PROCESSING_STARTED = 'processing_started', _('Processing started')
        EXTRACTED = 'extracted', _('Details extracted')
        FAILED = 'failed', _('Processing failed')
        RETRIED = 'retried', _('Retry requested')
        REVIEWED = 'reviewed', _('Corrections saved')
        CONFIRMED = 'confirmed', _('Import confirmed')
        DISCARDED = 'discarded', _('Import discarded')

    statement_import = models.ForeignKey(
        StatementImport, on_delete=models.CASCADE, related_name='events')
    type = models.CharField(max_length=20, choices=Type.choices)
    # Empty for events written by the worker.
    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='+')
    details = models.JSONField(default=dict)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['pk']

    def save(self, *args: Any, **kwargs: Any) -> None:
        if self.pk is not None:
            raise TypeError('Audit events cannot be changed.')
        super().save(*args, **kwargs)
