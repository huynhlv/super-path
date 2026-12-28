"""Decide what stops a reviewed statement from being confirmed.

An error blocks confirmation. A warning must be acknowledged by the member, by
its key, for the exact revision it was raised on.
"""
from dataclasses import dataclass
from datetime import date
from typing import Literal, TypedDict

from django.utils.translation import gettext as _

from su_accounts.models import Transaction

from .contract import (
    BALANCES,
    DEDUCTIONS,
    SCALAR_FIELDS,
    TOTAL_CATEGORIES,
    ExtractedValues,
    StatementValues,
)
from .parser import to_date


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


def _issue(severity: Literal['error', 'warning'], code: str, field: str, message: str) -> Issue:
    return {
        'key': f'{code}:{field}', 'code': code, 'severity': severity, 'field': field,
        'message': message,
    }


def _money(cents: int) -> str:
    sign = '-' if cents < 0 else ''
    return f'{sign}${abs(cents) // 100:,}.{abs(cents) % 100:02d}'


def _extraction_issues(
    values: StatementValues, normalised: StatementValues, extracted: ExtractedValues,
) -> list[Issue]:
    """Doubts from extraction that the member has not settled by editing."""
    issues = []
    for name, field in extracted['fields'].items():
        unchanged = values.get(name) == normalised.get(name)
        if 'ambiguous' in field['warnings'] and unchanged and values.get(name) is not None:
            issues.append(_issue('warning', 'ambiguous', name, _(
                'The statement shows more than one value: %(values)s. Check which one is right.',
            ) % {'values': ', '.join(field['candidates'])}))
    for index, row in enumerate(values['transactions']):
        if row not in normalised['transactions']:
            continue
        source = extracted['transactions'][normalised['transactions'].index(row)]
        if 'several_amounts' in source['warnings']:
            issues.append(_issue('warning', 'several_amounts', f'transactions.{index}.amount_cents', _(
                'This line shows more than one amount. Check that the right one was used.')))
    if extracted['unread_rows']:
        issues.append(_issue('warning', 'unread_rows', 'transactions', _(
            'Lines that look like transactions but could not be read: %(count)s. Add any that are missing.',
        ) % {'count': len(extracted['unread_rows'])}))
    return issues


def _unusual_sign(category: str | None, cents: int | None) -> bool:
    """Investment earnings are left out: a loss is as normal as a gain."""
    if not cents or category in (None, Transaction.Category.INVESTMENT_EARNING.value):
        return False
    return (cents > 0) == (category in DEDUCTIONS)


def _transaction_issues(values: StatementValues) -> list[Issue]:
    issues = []
    start, end = to_date(values['period_start']), to_date(values['period_end'])
    seen: set[tuple[object, ...]] = set()
    for index, row in enumerate(values['transactions']):
        path = f'transactions.{index}'
        for name in ('date', 'category', 'description', 'amount_cents'):
            if row.get(name) in (None, ''):
                issues.append(_issue('error', 'required', f'{path}.{name}', _('Enter a value.')))
        day = to_date(row['date'])
        if day and start and end and start <= end and not start <= day <= end:
            issues.append(_issue('error', 'outside_period', f'{path}.date', _(
                'This date is outside the statement period.')))
        if _unusual_sign(row['category'], row['amount_cents']):
            issues.append(_issue('warning', 'unusual_sign', f'{path}.amount_cents', _(
                'Fees and insurance premiums are normally negative, and contributions positive.')))
        identity = tuple(row.values())
        if identity in seen:
            issues.append(_issue('warning', 'duplicate', path, _(
                'This transaction is the same as another one in this statement.')))
        seen.add(identity)
    return issues


def _total_issues(values: StatementValues) -> list[Issue]:
    issues = []
    totals: dict[str, int | None] = {name: values.get(name) for name in TOTAL_CATEGORIES}  # type: ignore[misc]
    for name, category in TOTAL_CATEGORIES.items():
        total = totals[name]
        if total is None:
            continue
        if _unusual_sign(category, total):
            issues.append(_issue('warning', 'unusual_sign', name, _(
                'Fees and insurance premiums are normally negative, and contributions positive.')))
        listed = sum(
            row['amount_cents'] or 0
            for row in values['transactions'] if row['category'] == category
        )
        if listed != total:
            issues.append(_issue('warning', 'total_mismatch', name, _(
                'The listed transactions add up to %(listed)s, not %(total)s.',
            ) % {'listed': _money(listed), 'total': _money(total)}))

    opening, closing = values['opening_balance_cents'], values['closing_balance_cents']
    known = [total for total in totals.values() if total is not None]
    if opening is not None and closing is not None and len(known) == len(totals):
        expected = opening + sum(known)
        if expected != closing:
            issues.append(_issue('warning', 'balance_mismatch', 'closing_balance_cents', _(
                'The opening balance and totals add up to %(expected)s, not %(closing)s.',
            ) % {'expected': _money(expected), 'closing': _money(closing)}))
    return issues


def _account_issues(values: StatementValues, account: AccountContext) -> list[Issue]:
    issues = []
    if account.period_taken:
        issues.append(_issue('error', 'period_overlap', 'period_start', _(
            'Your account already has data for part of this period.')))
    fund, start = values['fund_name'], to_date(values['period_start'])
    if fund and fund.casefold() != account.fund_name.casefold():
        issues.append(_issue('warning', 'different_fund', 'fund_name', _(
            'Your account is with %(fund)s.') % {'fund': account.fund_name}))
    opening = values['opening_balance_cents']
    if (
        start and start > account.period_end
        and opening is not None and opening != account.closing_balance_cents
    ):
        issues.append(_issue('warning', 'opening_balance_mismatch', 'opening_balance_cents', _(
            'Your previous closing balance was %(balance)s.',
        ) % {'balance': _money(account.closing_balance_cents)}))
    return issues


def find_issues(
    values: StatementValues,
    normalised: StatementValues,
    extracted: ExtractedValues,
    account: AccountContext,
) -> list[Issue]:
    issues = [
        _issue('error', 'required', name, _('Enter a value.'))
        for name in SCALAR_FIELDS if values.get(name) in (None, '')
    ]
    issues += [
        _issue('error', 'negative_balance', name, _('A balance cannot be negative.'))
        for name in BALANCES if (values.get(name) or 0) < 0  # type: ignore[operator]
    ]
    start, end = to_date(values['period_start']), to_date(values['period_end'])
    if start and end and end <= start:
        issues.append(_issue('error', 'period_order', 'period_end', _(
            'The period must end after it starts.')))
    issues += _extraction_issues(values, normalised, extracted)
    issues += _account_issues(values, account)
    issues += _transaction_issues(values)
    issues += _total_issues(values)
    return issues
