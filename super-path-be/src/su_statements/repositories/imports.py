from collections.abc import Iterable
from datetime import datetime
from uuid import UUID

from django.db.models import Count, QuerySet

from su_accounts.models import MemberAccount
from su_statements.models import StatementImport


def save_import(item: StatementImport) -> None:
    item.save()


# One member's imports


def list_for_account(account: MemberAccount) -> QuerySet[StatementImport]:
    return account.statement_imports.not_discarded().without_content()


def get_for_account(account: MemberAccount, uuid: UUID, *, lock: bool = False) -> StatementImport:
    """Raises DoesNotExist for another member's import. A lock needs a
    transaction, and is held until it ends."""
    imports = account.statement_imports.all()
    if lock:
        imports = imports.select_for_update(of=('self',))
    return imports.get(uuid=uuid)


# The worker's queue. Call the lock functions inside a transaction.


def lock_next_queued() -> StatementImport | None:
    """The oldest queued import that no other worker is claiming."""
    return (
        StatementImport.objects.select_for_update(skip_locked=True)
        .queued()
        .order_by('created_at')
        .first()
    )


def lock_claimed(claimed: StatementImport) -> StatementImport | None:
    """The import, if the attempt it was claimed for is still running."""
    return (
        StatementImport.objects.select_for_update()
        .processing()
        .filter(pk=claimed.pk, attempts=claimed.attempts)
        .first()
    )


def list_stale(cutoff: datetime) -> QuerySet[StatementImport]:
    return StatementImport.objects.stale(cutoff)


# Every member's imports, for monitoring


def list_by_status(statuses: Iterable[str]) -> QuerySet[StatementImport]:
    return StatementImport.objects.with_status(statuses).select_related('account').without_content()


def get_any(uuid: UUID) -> StatementImport:
    return StatementImport.objects.select_related('account').get(uuid=uuid)


def count_by_status() -> dict[str, int]:
    return dict(StatementImport.objects.order_by().values_list('status').annotate(Count('pk')))


def count_failures() -> list[tuple[str, int]]:
    """Failure codes, the most common first."""
    return list(
        StatementImport.objects.failed().order_by()
        .values_list('failure_code').annotate(count=Count('pk')).order_by('-count', 'failure_code')
    )


def find_longest_waiting() -> StatementImport | None:
    return StatementImport.objects.queued().order_by('updated_at').first()
