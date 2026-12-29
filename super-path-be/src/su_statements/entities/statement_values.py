"""The shape shared by extraction, review and confirmation.

`StatementValues` is stored as JSON for the normalised and the reviewed values.
A value of None means "not known"; it is never replaced by a guess or a zero.
Money is integer cents, signed by its effect on the balance, so fees and
insurance premiums are normally negative.
"""
from datetime import date
from typing import Literal, TypedDict

Confidence = Literal['high', 'medium', 'low']


class TransactionValues(TypedDict):
    date: str | None
    category: str | None
    description: str
    amount_cents: int | None


class StatementValues(TypedDict):
    fund_name: str | None
    period_start: str | None
    period_end: str | None
    opening_balance_cents: int | None
    closing_balance_cents: int | None
    employer_contributions_cents: int | None
    employee_contributions_cents: int | None
    investment_earnings_cents: int | None
    fees_cents: int | None
    insurance_cents: int | None
    transactions: list[TransactionValues]


class ExtractedField(TypedDict):
    """Text exactly as printed. `candidates` holds every different value found."""

    raw: str | None
    confidence: Confidence
    warnings: list[str]
    candidates: list[str]


class ExtractedRow(TypedDict):
    raw: str
    confidence: Confidence
    warnings: list[str]


class ExtractedValues(TypedDict):
    fields: dict[str, ExtractedField]
    transactions: list[ExtractedRow]
    unread_rows: list[str]


def to_date(value: str | None) -> date | None:
    """Dates are stored as ISO text."""
    return date.fromisoformat(value) if value else None
