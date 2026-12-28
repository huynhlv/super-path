"""Turn statement text into extracted (as printed) and normalised values.

Pure functions: no database and no PDF handling. Nothing is guessed silently. A
value that is missing is None, and one that is doubtful carries a warning.
"""
import re
import unicodedata
from dataclasses import dataclass
from datetime import date, datetime

from .contract import (
    DEDUCTIONS,
    MAX_AMOUNT_CENTS,
    MAX_BALANCE_CENTS,
    MAX_TRANSACTIONS,
    SCALAR_FIELDS,
    TOTAL_CATEGORIES,
    Confidence,
    ExtractedField,
    ExtractedRow,
    ExtractedValues,
    StatementValues,
    TransactionValues,
)

MONTH = (
    r'(?:jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|june?|july?|aug(?:ust)?'
    r'|sept?(?:ember)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)'
)
DATE = rf'(?:\d{{1,2}} {MONTH} \d{{4}}|\d{{1,2}}/\d{{1,2}}/\d{{4}}|\d{{4}}-\d{{2}}-\d{{2}})'
NUMBER = r'(?:\d{1,3}(?:,\d{3})+|\d+)\.\d{2}'
MONEY = rf'(?:\(\$?{NUMBER}\)|-?\$?{NUMBER}(?!\d)|\$-{NUMBER})'

# For each field, the label used by most statements, then accepted alternatives.
MONEY_LABELS: dict[str, tuple[str, str]] = {
    'opening_balance_cents': (
        r'opening balance', r'(?:balance at start|starting balance|previous balance)',
    ),
    'closing_balance_cents': (
        r'closing balance', r'(?:balance at end|ending balance|current balance|account balance)',
    ),
    'employer_contributions_cents': (
        r'employer contributions?',
        r'(?:super(?:annuation)? guarantee(?: contributions?)?|sg contributions?)',
    ),
    'employee_contributions_cents': (
        r'(?:employee|member) contributions?',
        r'(?:personal contributions?|salary sacrifice(?: contributions?)?)',
    ),
    'investment_earnings_cents': (
        r'investment earnings?', r'(?:investment returns?|net earnings)',
    ),
    'fees_cents': (r'fees', r'(?:administration fees?|fees (?:and|&) costs)'),
    'insurance_cents': (r'insurance premiums?', r'(?:insurance(?: cover)?|premiums)'),
}

# Tried on the start of a transaction, then anywhere in it.
CATEGORY_PATTERNS: dict[str, str] = {
    'employer_contribution': r'employer contributions?|super(?:annuation)? guarantee',
    'employee_contribution': (
        r'(?:employee|member|personal) contributions?|salary sacrifice(?: contributions?)?'
    ),
    'investment_earning': r'investment (?:earnings?|returns?)',
    'fee': r'fees?',
    'insurance': r'insurance(?: premiums?)?',
}

ROW = re.compile(rf'^(?P<date>{DATE})\s+(?P<text>.*?)\s*(?P<amounts>{MONEY}(?:\s+{MONEY})*)$', re.I)
ROW_START = re.compile(rf'^{DATE}\b', re.I)


@dataclass(frozen=True)
class ParsedStatement:
    extracted: ExtractedValues
    normalised: StatementValues

    @property
    def is_statement(self) -> bool:
        """Whether enough was recognised for a review to be worthwhile."""
        return self.normalised['closing_balance_cents'] is not None or (
            self.normalised['period_start'] is not None and bool(self.normalised['transactions'])
        )


def parse_money(raw: str) -> int | None:
    """Signed cents, without going through a float."""
    digits = re.sub(r'[^\d]', '', raw)
    if not re.search(r'\.\d{2}\)?$', raw) or not digits:
        return None
    cents = int(digits)
    return -cents if '-' in raw or raw.startswith('(') else cents


def parse_day(raw: str) -> str | None:
    """An ISO date. Numeric dates are day first, as printed in Australia."""
    text = raw.strip()
    # %b and %B depend on the locale, which nothing in this project changes.
    parts = text.split(' ')
    if len(parts) == 3:
        text = f'{parts[0]} {parts[1][:3]} {parts[2]}'
    for pattern in ('%d %b %Y', '%d/%m/%Y', '%Y-%m-%d'):
        try:
            return datetime.strptime(text, pattern).date().isoformat()
        except ValueError:
            continue
    return None


def _clean_lines(text: str) -> list[str]:
    text = unicodedata.normalize('NFKC', text)
    text = re.sub(r'[\u2010-\u2015\u2212]', '-', text)
    lines = (re.sub(r'\s+', ' ', line).strip() for line in text.splitlines())
    # "- $5.00" and "$ 5.00" are printed by some statements.
    return [re.sub(r'(?<![\w])(-?) ?\$ ?(?=[\d-])', r'\1$', line) for line in lines if line]


def _field(found: list[tuple[str, Confidence]], values: list[object]) -> ExtractedField:
    """Summarise every place a field was found. `values` are those texts normalised."""
    if not found:
        return {'raw': None, 'confidence': 'low', 'warnings': ['missing'], 'candidates': []}
    raw, confidence = found[0]
    warnings = []
    if values[0] is None:
        warnings.append('unreadable')
    if len(set(values)) > 1:
        warnings.append('ambiguous')
    elif confidence != 'high':
        warnings.append('alternative_label')
    return {
        'raw': raw,
        'confidence': 'low' if 'ambiguous' in warnings or values[0] is None else confidence,
        'warnings': warnings,
        'candidates': list(dict.fromkeys(text for text, _ in found)),
    }


def _find_money(lines: list[str], labels: tuple[str, str]) -> list[tuple[str, Confidence]]:
    grades: tuple[Confidence, Confidence] = ('high', 'medium')
    for label, grade in zip(labels, grades, strict=True):
        pattern = re.compile(
            rf'^(?:total )?{label}(?: (?:as at|at|on) {DATE})? ?:? ?(?P<amount>{MONEY})$', re.I,
        )
        found = [(match['amount'], grade) for line in lines if (match := pattern.match(line))]
        if found:
            return found
    return []


def _find_fund(lines: list[str]) -> list[tuple[str, Confidence]]:
    pattern = re.compile(r'^(?:super(?:annuation)? )?fund(?: name)? ?: ?(?P<name>.+)$', re.I)
    found: list[tuple[str, Confidence]] = [
        (match['name'][:200], 'high') for line in lines if (match := pattern.match(line))
    ]
    if found:
        return found
    # Without a label, a heading such as "Example Super Fund" is likely but not certain.
    heading = re.compile(r'^[\w&\' ]{0,80}\bsuper(?:annuation)?(?: fund)?$', re.I)
    return [(line, 'medium') for line in lines[:5] if heading.match(line)][:1]


def _find_period(lines: list[str]) -> list[tuple[str, str]]:
    pattern = re.compile(
        rf'^(?:(?:statement|reporting) )?period ?:? ?(?:from )?(?P<start>{DATE}) ?(?:to|-) ?(?P<end>{DATE})$',
        re.I,
    )
    return [(m['start'], m['end']) for line in lines if (m := pattern.match(line))]


def _categorise(text: str) -> tuple[str | None, str]:
    """The category and the remaining description. None when unclear."""
    for category, pattern in CATEGORY_PATTERNS.items():
        if match := re.match(rf'(?:{pattern})\b[ :-]*', text, re.I):
            rest = text[match.end():]
            # "Insurance administration fee" starts like one category and names another.
            if category == 'fee' or not re.search(r'\bfees?\b', rest, re.I):
                return category, rest or text
            return None, text
    matches = [
        category for category, pattern in CATEGORY_PATTERNS.items()
        if re.search(rf'\b(?:{pattern})\b', text, re.I)
    ]
    return (matches[0] if len(matches) == 1 else None), text


def _amount(cents: int | None, limit: int) -> int | None:
    return cents if cents is not None and abs(cents) <= limit else None


def _parse_rows(
    lines: list[str], *, signs_printed: bool,
) -> tuple[list[ExtractedRow], list[TransactionValues], list[str]]:
    rows: list[ExtractedRow] = []
    values: list[TransactionValues] = []
    unread: list[str] = []
    for line in lines:
        if not ROW_START.match(line):
            continue
        match = ROW.match(line)
        if match is None or len(rows) >= MAX_TRANSACTIONS:
            unread.append(line[:300])
            continue
        warnings = []
        category, description = _categorise(match['text'])
        if category is None:
            warnings.append('unclear_category')
        amounts = re.findall(MONEY, match['amounts'])
        if len(amounts) > 1:
            # Probably a running balance after the amount.
            warnings.append('several_amounts')
        amount = _amount(parse_money(amounts[0]), MAX_AMOUNT_CENTS)
        if amount is not None and category in DEDUCTIONS and not signs_printed:
            amount = -amount
        day = parse_day(match['date'])
        if day is None or amount is None:
            warnings.append('unreadable')
        rows.append({
            'raw': line[:300], 'confidence': 'low' if warnings else 'high', 'warnings': warnings,
        })
        values.append({
            'date': day,
            'category': category,
            'description': description[:200],
            'amount_cents': amount,
        })
    return rows, values, unread


def parse_statement(text: str) -> ParsedStatement:
    lines = _clean_lines(text)
    fields: dict[str, ExtractedField] = {}
    normalised: StatementValues = {
        'fund_name': None,
        'period_start': None,
        'period_end': None,
        'opening_balance_cents': None,
        'closing_balance_cents': None,
        'employer_contributions_cents': None,
        'employee_contributions_cents': None,
        'investment_earnings_cents': None,
        'fees_cents': None,
        'insurance_cents': None,
        'transactions': [],
    }

    funds = _find_fund(lines)
    fields['fund_name'] = _field(funds, [name.casefold() for name, _ in funds])
    normalised['fund_name'] = funds[0][0] if funds else None

    periods = _find_period(lines)
    starts = [parse_day(start) for start, _ in periods]
    ends = [parse_day(end) for _, end in periods]
    fields['period_start'] = _field([(start, 'high') for start, _ in periods], list(starts))
    fields['period_end'] = _field([(end, 'high') for _, end in periods], list(ends))
    normalised['period_start'] = starts[0] if starts else None
    normalised['period_end'] = ends[0] if ends else None

    found_money = {name: _find_money(lines, labels) for name, labels in MONEY_LABELS.items()}
    # Some statements print deductions as "$185.00", others as "-$185.00". One
    # negative deduction shows that this statement prints its signs.
    printed = [raw for name in ('fees_cents', 'insurance_cents') for raw, _ in found_money[name]]
    printed += [
        amount[0] for line in lines
        if (match := ROW.match(line))
        and _categorise(match['text'])[0] in DEDUCTIONS
        and (amount := re.findall(MONEY, match['amounts']))
    ]
    signs_printed = any((parse_money(raw) or 0) < 0 for raw in printed)

    for name, found in found_money.items():
        limit = MAX_AMOUNT_CENTS if name in TOTAL_CATEGORIES else MAX_BALANCE_CENTS
        amounts = [_amount(parse_money(raw), limit) for raw, _ in found]
        if TOTAL_CATEGORIES.get(name) in DEDUCTIONS and not signs_printed:
            amounts = [None if cents is None else -cents for cents in amounts]
        if name not in TOTAL_CATEGORIES:
            amounts = [cents if cents is not None and cents >= 0 else None for cents in amounts]
        fields[name] = _field(found, list(amounts))
        normalised[name] = amounts[0] if amounts else None  # type: ignore[literal-required]

    rows, transactions, unread = _parse_rows(lines, signs_printed=signs_printed)
    normalised['transactions'] = transactions
    return ParsedStatement(
        extracted={
            'fields': {name: fields[name] for name in SCALAR_FIELDS},
            'transactions': rows,
            'unread_rows': unread,
        },
        normalised=normalised,
    )


def to_date(value: str | None) -> date | None:
    return date.fromisoformat(value) if value else None
