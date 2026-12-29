"""The steps the `process_imports` command runs for each queued import."""
import logging
from typing import Any

from django.conf import settings
from django.db import transaction
from django.utils import timezone

from su_statements.constants.imports import ImportEventType, ImportFailureCode, ImportStatus
from su_statements.models import StatementImport
from su_statements.repositories import imports

from .parser import parse_statement
from .pdf_text import PdfTextError, read_pdf_text
from .workflow import move

logger = logging.getLogger(__name__)


def claim_next_import() -> StatementImport | None:
    with transaction.atomic():
        item = imports.lock_next_queued()
        if item is None:
            return None
        item.attempts += 1
        item.processing_started_at = timezone.now()
        move(item, ImportStatus.PROCESSING, ImportEventType.PROCESSING_STARTED, attempt=item.attempts)
    return item


def _finish(claimed: StatementImport, **result: Any) -> None:
    """Store a result, unless the import was discarded or given to another
    worker in the meantime."""
    failure: str = result.pop('failure', '')
    with transaction.atomic():
        item = imports.lock_claimed(claimed)
        if item is None:
            return
        if failure:
            item.failure_code = failure
            move(item, ImportStatus.FAILED, ImportEventType.FAILED, code=failure)
            return
        for name, value in result.items():
            setattr(item, name, value)
        item.revision = 1
        move(item, ImportStatus.REVIEW_REQUIRED, ImportEventType.EXTRACTED)


def process_import(claimed: StatementImport) -> None:
    try:
        with claimed.file.open('rb') as file:
            content = file.read()
        text = read_pdf_text(
            content,
            max_pages=settings.STATEMENT_MAX_PAGES,
            timeout=settings.STATEMENT_EXTRACTION_TIMEOUT_SECONDS,
        )
        parsed = parse_statement(text)
        if not parsed.is_statement:
            raise PdfTextError(ImportFailureCode.NOT_A_STATEMENT)
        _finish(
            claimed,
            raw_text=text,
            extracted_values=parsed.extracted,
            normalised_values=parsed.normalised,
            reviewed_values=parsed.normalised,
        )
    except PdfTextError as exc:
        _finish(claimed, failure=exc.code)
    except Exception as exc:
        # The message could quote the statement, so log only the kind of error.
        logger.error('Import %s failed: %s', claimed.pk, type(exc).__name__)
        _finish(claimed, failure=ImportFailureCode.INTERNAL)


def fail_stale_imports() -> None:
    """Imports whose worker died become failed, so the member can retry."""
    cutoff = timezone.now() - settings.STATEMENT_STALE_AFTER
    for item in imports.list_stale(cutoff):
        _finish(item, failure=ImportFailureCode.INTERRUPTED)
