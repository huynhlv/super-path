"""Statement import workflow.

    queued -> processing -> review_required -> confirmed
                 |                |
                 v                v
              failed ---------> discarded (from any state except confirmed)
              failed -> queued (retry)

Every change of state goes through `move`, on a locked row, with an audit event.
"""
from typing import Any

from django.contrib.auth.models import User
from django.utils.translation import gettext as _
from rest_framework import status
from rest_framework.exceptions import APIException

from su_statements.constants.imports import TRANSITIONS, ImportEventType, ImportStatus
from su_statements.models import StatementImport
from su_statements.repositories import events, imports


class ImportConflict(APIException):
    """The request does not fit the import's current state."""

    status_code = status.HTTP_409_CONFLICT

    def __init__(self, code: str, message: str, **extra: Any) -> None:
        super().__init__({'detail': message, 'code': code, **extra})


def record(
    item: StatementImport, event: ImportEventType, actor: User | None = None, **details: Any,
) -> None:
    events.add_event(item, event, actor, details)


def move(
    item: StatementImport, target: ImportStatus, event: ImportEventType,
    actor: User | None = None, **details: Any,
) -> None:
    """Change state and save. The caller holds the row lock."""
    if target not in TRANSITIONS[item.status]:
        raise ImportConflict('wrong_status', _('This import has changed. Reload the page.'))
    item.status = target
    imports.save_import(item)
    record(item, event, actor, **details)
