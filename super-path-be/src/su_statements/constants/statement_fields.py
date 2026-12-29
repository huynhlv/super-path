from su_accounts.constants.transactions import TOTAL_CATEGORIES, TransactionCategory

DEDUCTIONS = frozenset({TransactionCategory.FEE.value, TransactionCategory.INSURANCE.value})
BALANCES = ('opening_balance_cents', 'closing_balance_cents')
SCALAR_FIELDS = (
    'fund_name', 'period_start', 'period_end', *BALANCES, *TOTAL_CATEGORIES,
)

MAX_BALANCE_CENTS = 100_000_000_000
MAX_AMOUNT_CENTS = 2_000_000_000  # Fits Transaction.amount_cents.
MAX_TRANSACTIONS = 500
