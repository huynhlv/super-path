"""Read-only monitoring of every member's imports.

Administrators see how imports are going, not what is in them: no names, file
names, statement text or amounts. Each function checks its own permission.
"""
from typing import Any, TypeVar

from django.conf import settings
from django.contrib.auth.models import User
from django.core.exceptions import PermissionDenied
from django.core.paginator import Page, Paginator
from django.db.models import Count, Model, QuerySet
from django.utils import timezone
from django.utils.translation import gettext as _
from rest_framework.exceptions import NotFound, ValidationError

from sucore.hashids import decode_id

from .contract import SCALAR_FIELDS
from .models import StatementImport, StatementImportEvent
from .services import get_issues

MONITOR = 'statements.monitor_imports'
AUDIT = 'statements.view_import_audit'

PAGE_SIZE = 25

Status = StatementImport.Status
VIEWS: dict[str, tuple[str, ...]] = {
    'all': tuple(Status.values),
    'failed': (Status.FAILED,),
    'incomplete': (Status.QUEUED, Status.PROCESSING, Status.REVIEW_REQUIRED),
    'confirmed': (Status.CONFIRMED,),
    'discarded': (Status.DISCARDED,),
}

M = TypeVar('M', bound=Model)


def _require(user: User, permission: str) -> None:
    if not user.has_perm(permission):
        raise PermissionDenied


def _page(rows: QuerySet[M], number: str | None) -> Page[M]:
    """The requested page, or the nearest one that exists."""
    return Paginator(rows, PAGE_SIZE).get_page(number)


def get_overview(user: User) -> dict[str, Any]:
    _require(user, MONITOR)
    imports = StatementImport.objects.order_by()
    counts = dict(imports.values_list('status').annotate(Count('pk')))
    failures = (
        imports.filter(status=Status.FAILED)
        .values_list('failure_code').annotate(count=Count('pk')).order_by('-count', 'failure_code')
    )
    oldest = imports.filter(status=Status.QUEUED).order_by('updated_at').first()
    waiting_since = oldest.updated_at if oldest else None
    return {
        'counts': {status: counts.get(status, 0) for status in Status.values},
        'failures': [
            {'code': code, 'message': str(StatementImport.FailureCode(code).label), 'count': count}
            for code, count in failures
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
    imports = (
        StatementImport.objects.filter(status__in=VIEWS[view])
        .select_related('account')
        .defer('raw_text', 'extracted_values', 'normalised_values', 'reviewed_values')
    )
    return _page(imports, page)


def _find(public_id: str) -> StatementImport:
    try:
        return StatementImport.objects.select_related('account').get(pk=decode_id(public_id))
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
        'events': list(item.events.all()) if user.has_perm(AUDIT) else None,
    }


def list_audit_events(user: User, *, page: str | None) -> Page[StatementImportEvent]:
    _require(user, AUDIT)
    return _page(StatementImportEvent.objects.order_by('-pk'), page)
