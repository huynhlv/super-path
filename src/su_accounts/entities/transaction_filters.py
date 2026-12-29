from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True)
class TransactionFilters:
    """None means "do not filter"."""

    category: str | None = None
    start: date | None = None
    end: date | None = None
