"""The shape shared by extraction, review and confirmation.

`StatementValues` is stored as JSON for the normalised and the reviewed values.
A value of None means "not known"; it is never replaced by a guess or a zero.
Money is integer cents, signed by its effect on the balance, so fees and
insurance premiums are normally negative.
"""
from typing import Literal, TypedDict

from su_accounts.models import Transaction

Confidence = Literal['high', 'medium', 'low']

TOTAL_CATEGORIES: dict[str, str] = {
    'employer_contributions_cents': Transaction.Category.EMPLOYER_CONTRIBUTION.value,
    'employee_contributions_cents': Transaction.Category.EMPLOYEE_CONTRIBUTION.value,
    'investment_earnings_cents': Transaction.Category.INVESTMENT_EARNING.value,
    'fees_cents': Transaction.Category.FEE.value,
    'insurance_cents': Transaction.Category.INSURANCE.value,
}
DEDUCTIONS = frozenset({Transaction.Category.FEE.value, Transaction.Category.INSURANCE.value})
BALANCES = ('opening_balance_cents', 'closing_balance_cents')
SCALAR_FIELDS = (
    'fund_name', 'period_start', 'period_end', *BALANCES, *TOTAL_CATEGORIES,
)

MAX_BALANCE_CENTS = 100_000_000_000
MAX_AMOUNT_CENTS = 2_000_000_000  # Fits Transaction.amount_cents.
MAX_TRANSACTIONS = 500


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
