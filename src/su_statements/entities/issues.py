from dataclasses import dataclass
from datetime import date
from typing import Literal, TypedDict


class Issue(TypedDict):
    key: str
    code: str
    severity: Literal['error', 'warning']
    field: str
    message: str


@dataclass(frozen=True)
class AccountContext:
    fund_name: str
    period_end: date
    closing_balance_cents: int
    # The reviewed period overlaps a period the account already has.
    period_taken: bool
