from datetime import date

from django.utils.dateparse import parse_date
from django.utils.translation import gettext as _

from su_accounts.constants.transactions import TransactionCategory
from su_accounts.entities.transaction_filters import TransactionFilters


class InvalidTransactionFilter(ValueError):
    pass


def _read_date(raw: str | None, message: str) -> date | None:
    if not raw:
        return None
    try:
        parsed = parse_date(raw)
    except ValueError:  # Well formed, but no such day, like 2025-02-30.
        parsed = None
    if parsed is None:
        raise InvalidTransactionFilter(message)
    return parsed


def read_transaction_filters(
    *, category: str | None, start: str | None, end: str | None,
) -> TransactionFilters:
    if category and category not in TransactionCategory.values:
        raise InvalidTransactionFilter(_('Invalid category.'))
    return TransactionFilters(
        category=category or None,
        start=_read_date(start, _('Invalid start date.')),
        end=_read_date(end, _('Invalid end date.')),
    )
