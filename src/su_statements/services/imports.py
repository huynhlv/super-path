"""What a member can do with their own statement imports."""
import hashlib
from typing import Any
from uuid import uuid4

from django.contrib.auth.models import User
from django.core.files.base import ContentFile
from django.core.files.uploadedfile import UploadedFile
from django.db import IntegrityError, transaction
from django.db.models import QuerySet
from django.utils.translation import gettext as _
from rest_framework.exceptions import NotFound

from su_accounts.constants.permissions import CHANGE_ACCOUNT, VIEW_ACCOUNT
from su_accounts.models import MemberAccount
from su_accounts.repositories import accounts, statements, transactions
from su_accounts.services.accounts import get_member_account
from su_statements.constants.imports import ImportEventType, ImportStatus
from su_statements.constants.statement_fields import SCALAR_FIELDS
from su_statements.entities.issues import AccountContext, Issue
from su_statements.entities.statement_values import StatementValues, to_date
from su_statements.models import StatementImport
from su_statements.repositories import imports
from su_statements.serializers.imports import StatementValuesSerializer
from su_statements.validations.statement import find_issues
from su_statements.validations.upload import read_upload
from sucore.hashids import decode_id

from .workflow import ImportConflict, move, record

# Reading


def _require_account(user: User, permission: str) -> MemberAccount:
    account = get_member_account(user, permission)
    if account is None:
        raise NotFound(_('No member account is available.'))
    return account


def list_imports(user: User) -> QuerySet[StatementImport]:
    account = _require_account(user, VIEW_ACCOUNT)
    return imports.list_for_account(account)


def _find(account: MemberAccount, public_id: str, *, lock: bool = False) -> StatementImport:
    """Other members' imports are reported as missing, like unknown ones."""
    try:
        return imports.get_for_account(account, decode_id(public_id), lock=lock)
    except (ValueError, StatementImport.DoesNotExist) as exc:
        raise NotFound(_('This import was not found.')) from exc


def get_import(user: User, public_id: str) -> StatementImport:
    return _find(_require_account(user, VIEW_ACCOUNT), public_id)


def _account_context(account: MemberAccount, values: StatementValues) -> AccountContext:
    start, end = to_date(values['period_start']), to_date(values['period_end'])
    return AccountContext(
        fund_name=account.fund_name,
        period_end=account.statement_period_end,
        closing_balance_cents=account.closing_balance_cents,
        period_taken=bool(start and end and statements.period_is_taken(account, start, end)),
    )


def get_issues(item: StatementImport) -> list[Issue]:
    if item.status != ImportStatus.REVIEW_REQUIRED:
        return []
    assert item.reviewed_values and item.normalised_values and item.extracted_values
    return find_issues(
        item.reviewed_values,
        item.normalised_values,
        item.extracted_values,
        _account_context(item.account, item.reviewed_values),
    )


# Member actions


def create_import(user: User, upload: 'UploadedFile[Any] | None') -> StatementImport:
    account = _require_account(user, CHANGE_ACCOUNT)
    name, content = read_upload(upload)
    item = StatementImport(
        account=account,
        original_filename=name,
        size_bytes=len(content),
        sha256=hashlib.sha256(content).hexdigest(),
    )
    item.file.save(f'{uuid4().hex}.pdf', ContentFile(content), save=False)
    try:
        with transaction.atomic():
            imports.save_import(item)
            record(item, ImportEventType.UPLOADED, user)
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
    move(item, ImportStatus.QUEUED, ImportEventType.RETRIED, user)
    return item


@transaction.atomic
def discard_import(user: User, public_id: str) -> StatementImport:
    """Give up on an import. The PDF is deleted; the record and audit stay."""
    item = _find(_require_account(user, CHANGE_ACCOUNT), public_id, lock=True)
    storage, name = item.file.storage, item.file.name
    item.file = ''
    move(item, ImportStatus.DISCARDED, ImportEventType.DISCARDED, user)
    if name:
        transaction.on_commit(lambda: storage.delete(name), robust=True)
    return item


def _check_revision(item: StatementImport, revision: int) -> None:
    if item.status != ImportStatus.REVIEW_REQUIRED or item.revision != revision:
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
        imports.save_import(item)
        record(item, ImportEventType.REVIEWED, user, changed_fields=changed)
    return item


@transaction.atomic
def confirm_import(
    user: User, public_id: str, *, revision: int, acknowledged: list[str],
) -> StatementImport:
    """Copy the reviewed values into the account, all or nothing."""
    account_id = _require_account(user, CHANGE_ACCOUNT).pk
    # Two imports confirmed together must not both see a free period.
    account = accounts.lock_account(account_id)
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

    statement = statements.create_statement(account, {name: values[name] for name in SCALAR_FIELDS})  # type: ignore[literal-required]
    transactions.add_transactions(statement, values['transactions'])
    # An older statement adds history without replacing the current balance.
    if statement.period_end > account.statement_period_end:
        accounts.show_statement(account, statement)

    item.statement = statement
    move(
        item, ImportStatus.CONFIRMED, ImportEventType.CONFIRMED, user,
        revision=item.revision, acknowledged_warnings=warnings,
    )
    return item
