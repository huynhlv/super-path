"""Read-only monitoring of every member's imports.

Administrators see how imports are going, not what is in them: no names, file
names, statement text or amounts. Each function checks its own permission.
"""
from typing import Any, TypeVar

from django.conf import settings
from django.contrib.auth.models import User
from django.core.exceptions import PermissionDenied
from django.core.paginator import Page, Paginator
from django.db.models import Model, QuerySet
from django.utils import timezone
from django.utils.translation import gettext as _
from rest_framework.exceptions import NotFound, ValidationError

from su_statements.constants.imports import ImportFailureCode, ImportStatus
from su_statements.constants.monitoring import PAGE_SIZE, VIEWS
from su_statements.constants.permissions import AUDIT, MONITOR
from su_statements.constants.statement_fields import SCALAR_FIELDS
from su_statements.models import StatementImport, StatementImportEvent
from su_statements.repositories import events, imports
from sucore.hashids import decode_id

from .imports import get_issues

M = TypeVar('M', bound=Model)


def _require(user: User, permission: str) -> None:
    if not user.has_perm(permission):
        raise PermissionDenied


def _page(rows: QuerySet[M], number: str | None) -> Page[M]:
    """The requested page, or the nearest one that exists."""
    return Paginator(rows, PAGE_SIZE).get_page(number)


def get_overview(user: User) -> dict[str, Any]:
    _require(user, MONITOR)
    counts = imports.count_by_status()
    oldest = imports.find_longest_waiting()
    waiting_since = oldest.updated_at if oldest else None
    return {
        'counts': {status: counts.get(status, 0) for status in ImportStatus.values},
        'failures': [
            {'code': code, 'message': str(ImportFailureCode(code).label), 'count': count}
            for code, count in imports.count_failures()
        ],
        'waiting_since': waiting_since,
        # A worker takes seconds, so a long wait means that none is running.
        'worker_delayed': (
            waiting_since is not None
            and timezone.now() - waiting_since > settings.STATEMENT_STALE_AFTER
        ),
    }


def list_all_imports(user: User, *, view: str, page: str | None) -> Page[StatementImport]:
    _require(user, MONITOR)
    if view not in VIEWS:
        raise ValidationError({'detail': _('Unknown view.')})
    return _page(imports.list_by_status(VIEWS[view]), page)


def _find(public_id: str) -> StatementImport:
    try:
        return imports.get_any(decode_id(public_id))
    except (ValueError, StatementImport.DoesNotExist) as exc:
        raise NotFound(_('This import was not found.')) from exc


def _extraction_summary(item: StatementImport) -> dict[str, Any] | None:
    """How well the PDF was read, without anything that was read from it."""
    if not item.extracted_values:
        return None
    extracted = item.extracted_values
    return {
        'fields': [
            {
                'name': name,
                'found': extracted['fields'][name]['raw'] is not None,
                'confidence': extracted['fields'][name]['confidence'],
            }
            # PostgreSQL does not keep the order of JSON keys.
            for name in SCALAR_FIELDS
        ],
        'transactions': len(extracted['transactions']),
        'unread_rows': len(extracted['unread_rows']),
    }


def get_any_import(user: User, public_id: str) -> tuple[StatementImport, dict[str, Any]]:
    """The import, and what is worked out for the detail page. `events` is None
    for users who may not see the audit history."""
    _require(user, MONITOR)
    item = _find(public_id)
    severities = [issue['severity'] for issue in get_issues(item)]
    return item, {
        'extraction': _extraction_summary(item),
        'open_issues': {
            'errors': severities.count('error'), 'warnings': severities.count('warning')},
        'events': events.list_for_import(item) if user.has_perm(AUDIT) else None,
    }


def list_audit_events(user: User, *, page: str | None) -> Page[StatementImportEvent]:
    _require(user, AUDIT)
    return _page(events.list_all(), page)
