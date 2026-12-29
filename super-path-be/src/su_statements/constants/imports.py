from django.db import models
from django.utils.translation import gettext_lazy as _


class ImportStatus(models.TextChoices):
    QUEUED = 'queued', _('Queued')
    PROCESSING = 'processing', _('Processing')
    REVIEW_REQUIRED = 'review_required', _('Review required')
    CONFIRMED = 'confirmed', _('Confirmed')
    FAILED = 'failed', _('Failed')
    DISCARDED = 'discarded', _('Discarded')


class ImportFailureCode(models.TextChoices):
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


class ImportEventType(models.TextChoices):
    UPLOADED = 'uploaded', _('Uploaded')
    PROCESSING_STARTED = 'processing_started', _('Processing started')
    EXTRACTED = 'extracted', _('Details extracted')
    FAILED = 'failed', _('Processing failed')
    RETRIED = 'retried', _('Retry requested')
    REVIEWED = 'reviewed', _('Corrections saved')
    CONFIRMED = 'confirmed', _('Import confirmed')
    DISCARDED = 'discarded', _('Import discarded')


# The statuses each status can change to.
TRANSITIONS: dict[str, frozenset[str]] = {
    ImportStatus.QUEUED: frozenset({ImportStatus.PROCESSING, ImportStatus.DISCARDED}),
    ImportStatus.PROCESSING: frozenset({ImportStatus.REVIEW_REQUIRED, ImportStatus.FAILED, ImportStatus.DISCARDED}),
    ImportStatus.REVIEW_REQUIRED: frozenset({ImportStatus.CONFIRMED, ImportStatus.DISCARDED}),
    ImportStatus.FAILED: frozenset({ImportStatus.QUEUED, ImportStatus.DISCARDED}),
    ImportStatus.CONFIRMED: frozenset(),
    ImportStatus.DISCARDED: frozenset(),
}
