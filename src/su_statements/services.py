"""Statement import workflow.

    queued -> processing -> review_required -> confirmed
                 |                |
                 v                v
              failed ---------> discarded (from any state except confirmed)
              failed -> queued (retry)

Every change of state goes through `_move`, on a locked row, with an audit event.
"""
import hashlib
import logging
from pathlib import PurePath
from typing import Any
from uuid import uuid4

from django.conf import settings
from django.contrib.auth.models import User
from django.core.files.base import ContentFile
from django.core.files.uploadedfile import UploadedFile
from django.db import IntegrityError, transaction
from django.db.models import QuerySet
from django.utils import timezone
from django.utils.translation import gettext as _
from rest_framework import status
from rest_framework.exceptions import APIException, NotFound, ValidationError

from su_accounts.models import MemberAccount, Statement, Transaction
from su_accounts.services import CHANGE_ACCOUNT, VIEW_ACCOUNT, get_member_account
from sucore.hashids import decode_id

from .contract import SCALAR_FIELDS, StatementValues
from .models import StatementImport, StatementImportEvent
from .parser import parse_statement, to_date
from .pdf_text import PdfTextError, read_pdf_text
from .serializers import StatementValuesSerializer
from .validation import AccountContext, Issue, find_issues

logger = logging.getLogger(__name__)

Status = StatementImport.Status
Event = StatementImportEvent.Type
FailureCode = StatementImport.FailureCode

TRANSITIONS: dict[str, frozenset[str]] = {
    Status.QUEUED: frozenset({Status.PROCESSING, Status.DISCARDED}),
    Status.PROCESSING: frozenset({Status.REVIEW_REQUIRED, Status.FAILED, Status.DISCARDED}),
    Status.REVIEW_REQUIRED: frozenset({Status.CONFIRMED, Status.DISCARDED}),
    Status.FAILED: frozenset({Status.QUEUED, Status.DISCARDED}),
    Status.CONFIRMED: frozenset(),
    Status.DISCARDED: frozenset(),
}


class ImportConflict(APIException):
    """The request does not fit the import's current state."""

    status_code = status.HTTP_409_CONFLICT

    def __init__(self, code: str, message: str, **extra: Any) -> None:
        super().__init__({'detail': message, 'code': code, **extra})


def _record(
    item: StatementImport, event: Event, actor: User | None = None, **details: Any,
) -> None:
    StatementImportEvent.objects.create(
        statement_import=item, type=event, actor=actor, details=details)


def _move(
    item: StatementImport, target: Status, event: Event, actor: User | None = None, **details: Any,
) -> None:
    """Change state and save. The caller holds the row lock."""
    if target not in TRANSITIONS[item.status]:
        raise ImportConflict('wrong_status', _('This import has changed. Reload the page.'))
    item.status = target
    item.save()
    _record(item, event, actor, **details)


# Reading


def _require_account(user: User, permission: str) -> MemberAccount:
    account = get_member_account(user, permission)
    if account is None:
        raise NotFound(_('No member account is available.'))
    return account


def list_imports(user: User) -> QuerySet[StatementImport]:
    account = _require_account(user, VIEW_ACCOUNT)
    return account.statement_imports.exclude(status=Status.DISCARDED).defer(
        'raw_text', 'extracted_values', 'normalised_values', 'reviewed_values')


def _find(account: MemberAccount, public_id: str, *, lock: bool = False) -> StatementImport:
    """Other members' imports are reported as missing, like unknown ones."""
    imports = account.statement_imports.all()
    if lock:
        imports = imports.select_for_update(of=('self',))
    try:
        return imports.get(pk=decode_id(public_id))
    except (ValueError, StatementImport.DoesNotExist) as exc:
        raise NotFound(_('This import was not found.')) from exc


def get_import(user: User, public_id: str) -> StatementImport:
    return _find(_require_account(user, VIEW_ACCOUNT), public_id)


def _account_context(account: MemberAccount, values: StatementValues) -> AccountContext:
    start, end = to_date(values['period_start']), to_date(values['period_end'])
    taken = False
    if start and end:
        taken = (
            (account.statement_period_start <= end and account.statement_period_end >= start)
            or account.statements.filter(period_start__lte=end, period_end__gte=start).exists()
            or account.transactions.filter(date__range=(start, end)).exists()
        )
    return AccountContext(
        fund_name=account.fund_name,
        period_end=account.statement_period_end,
        closing_balance_cents=account.closing_balance_cents,
        period_taken=taken,
    )


def get_issues(item: StatementImport) -> list[Issue]:
    if item.status != Status.REVIEW_REQUIRED:
        return []
    assert item.reviewed_values and item.normalised_values and item.extracted_values
    return find_issues(
        item.reviewed_values,
        item.normalised_values,
        item.extracted_values,
        _account_context(item.account, item.reviewed_values),
    )


# Member actions


def _read_upload(upload: 'UploadedFile[Any] | None') -> tuple[str, bytes]:
    if upload is None:
        raise ValidationError({'detail': _('Choose a PDF file.')})
    if (upload.size or 0) > settings.STATEMENT_MAX_UPLOAD_BYTES:
        raise ValidationError({'detail': _('The file is larger than %(size)s MB.') % {
            'size': settings.STATEMENT_MAX_UPLOAD_BYTES // (1024 * 1024)}})
    name = ''.join(c for c in PurePath(upload.name or '').name if c.isprintable())
    content: bytes = upload.read()
    # The browser's content type is only a claim, so look at the file itself.
    if not name.lower().endswith('.pdf') or not content.startswith(b'%PDF-'):
        raise ValidationError({'detail': _('Only PDF files can be imported.')})
    return name[-200:], content


def create_import(user: User, upload: 'UploadedFile[Any] | None') -> StatementImport:
    account = _require_account(user, CHANGE_ACCOUNT)
    name, content = _read_upload(upload)
    item = StatementImport(
        account=account,
        original_filename=name,
        size_bytes=len(content),
        sha256=hashlib.sha256(content).hexdigest(),
    )
    item.file.save(f'{uuid4().hex}.pdf', ContentFile(content), save=False)
    try:
        with transaction.atomic():
            item.save()
            _record(item, Event.UPLOADED, user)
    except IntegrityError as exc:
        item.file.delete(save=False)
        raise ImportConflict('duplicate_file', _('You have already uploaded this file.')) from exc
    except Exception:
        item.file.delete(save=False)
        raise
    return item


@transaction.atomic
def retry_import(user: User, public_id: str) -> StatementImport:
    item = _find(_require_account(user, CHANGE_ACCOUNT), public_id, lock=True)
    item.failure_code = ''
    _move(item, Status.QUEUED, Event.RETRIED, user)
    return item


@transaction.atomic
def discard_import(user: User, public_id: str) -> StatementImport:
    """Give up on an import. The PDF is deleted; the record and audit stay."""
    item = _find(_require_account(user, CHANGE_ACCOUNT), public_id, lock=True)
    storage, name = item.file.storage, item.file.name
    item.file = ''
    _move(item, Status.DISCARDED, Event.DISCARDED, user)
    if name:
        transaction.on_commit(lambda: storage.delete(name), robust=True)
    return item


def _check_revision(item: StatementImport, revision: int) -> None:
    if item.status != Status.REVIEW_REQUIRED or item.revision != revision:
        raise ImportConflict('changed', _('This import has changed. Reload the page.'))


@transaction.atomic
def save_review(
    user: User, public_id: str, *, revision: int, values: StatementValues,
) -> StatementImport:
    """Save the member's corrections. Values may still be incomplete."""
    item = _find(_require_account(user, CHANGE_ACCOUNT), public_id, lock=True)
    _check_revision(item, revision)
    before: StatementValues = item.reviewed_values  # type: ignore[assignment]
    changed = [name for name in (*SCALAR_FIELDS, 'transactions') if before.get(name) != values.get(name)]
    if changed:
        item.reviewed_values = values
        item.revision += 1
        item.save()
        _record(item, Event.REVIEWED, user, changed_fields=changed)
    return item


@transaction.atomic
def confirm_import(
    user: User, public_id: str, *, revision: int, acknowledged: list[str],
) -> StatementImport:
    """Copy the reviewed values into the account, all or nothing."""
    account_id = _require_account(user, CHANGE_ACCOUNT).pk
    # Two imports confirmed together must not both see a free period.
    account = MemberAccount.objects.select_for_update().get(pk=account_id)
    item = _find(account, public_id, lock=True)
    _check_revision(item, revision)

    # Stored values were checked when saved, but they are JSON, so check again.
    serializer = StatementValuesSerializer(data=item.reviewed_values)
    serializer.is_valid(raise_exception=True)
    values = serializer.to_values()

    issues = get_issues(item)
    warnings = [issue['key'] for issue in issues if issue['severity'] == 'warning']
    if len(warnings) < len(issues):
        raise ImportConflict(
            'has_errors', _('Correct the highlighted values before confirming.'), issues=issues)
    if not set(warnings) <= set(acknowledged):
        raise ImportConflict(
            'unacknowledged_warnings', _('Review every warning before confirming.'), issues=issues)

    statement = Statement.objects.create(
        account=account, **{name: values[name] for name in SCALAR_FIELDS})  # type: ignore[literal-required]
    # Read the dates back as dates rather than text.
    statement.refresh_from_db()
    Transaction.objects.bulk_create([
        Transaction(account=account, statement=statement, **row) for row in values['transactions']
    ])
    # An older statement adds history without replacing the current balance.
    if statement.period_end > account.statement_period_end:
        account.fund_name = statement.fund_name
        account.statement_period_start = statement.period_start
        account.statement_period_end = statement.period_end
        account.opening_balance_cents = statement.opening_balance_cents
        account.closing_balance_cents = statement.closing_balance_cents
        account.save()

    item.statement = statement
    _move(
        item, Status.CONFIRMED, Event.CONFIRMED, user,
        revision=item.revision, acknowledged_warnings=warnings,
    )
    return item


# Worker


def claim_next_import() -> StatementImport | None:
    with transaction.atomic():
        item = (
            StatementImport.objects.select_for_update(skip_locked=True)
            .filter(status=Status.QUEUED)
            .order_by('created_at')
            .first()
        )
        if item is None:
            return None
        item.attempts += 1
        item.processing_started_at = timezone.now()
        _move(item, Status.PROCESSING, Event.PROCESSING_STARTED, attempt=item.attempts)
    return item


def _finish(claimed: StatementImport, **result: Any) -> None:
    """Store a result, unless the import was discarded or given to another
    worker in the meantime."""
    failure: str = result.pop('failure', '')
    with transaction.atomic():
        item = (
            StatementImport.objects.select_for_update()
            .filter(pk=claimed.pk, status=Status.PROCESSING, attempts=claimed.attempts)
            .first()
        )
        if item is None:
            return
        if failure:
            item.failure_code = failure
            _move(item, Status.FAILED, Event.FAILED, code=failure)
            return
        for name, value in result.items():
            setattr(item, name, value)
        item.revision = 1
        _move(item, Status.REVIEW_REQUIRED, Event.EXTRACTED)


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
            raise PdfTextError(FailureCode.NOT_A_STATEMENT)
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
        _finish(claimed, failure=FailureCode.INTERNAL)


def fail_stale_imports() -> None:
    """Imports whose worker died become failed, so the member can retry."""
    cutoff = timezone.now() - settings.STATEMENT_STALE_AFTER
    stale = StatementImport.objects.filter(
        status=Status.PROCESSING, processing_started_at__lt=cutoff)
    for item in stale:
        _finish(item, failure=FailureCode.INTERRUPTED)
