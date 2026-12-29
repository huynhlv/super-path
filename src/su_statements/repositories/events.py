from typing import Any

from django.contrib.auth.models import User
from django.db.models import QuerySet

from su_statements.constants.imports import ImportEventType
from su_statements.models import StatementImport, StatementImportEvent


def add_event(
    item: StatementImport, event: ImportEventType, actor: User | None, details: dict[str, Any],
) -> None:
    StatementImportEvent.objects.create(
        statement_import=item, type=event, actor=actor, details=details)


def list_for_import(item: StatementImport) -> list[StatementImportEvent]:
    return list(item.events.all())


def list_all() -> QuerySet[StatementImportEvent]:
    return StatementImportEvent.objects.select_related('statement_import').only(
        'uuid', 'type', 'actor_id', 'details', 'created_at', 'statement_import__uuid',
    ).newest_first()
