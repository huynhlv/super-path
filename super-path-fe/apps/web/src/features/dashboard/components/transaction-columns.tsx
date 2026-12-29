import { Badge } from '@superpath/ui'
import type { SuDataTableColumn } from '@superpath/ui'
import type { createI18n } from '@/lib/i18n'
import { TRANSACTION_CATEGORIES } from '../constants'
import type { Transaction, TransactionCategory } from '../types'

export function transactionColumns({
  t,
  formatDate,
  formatMoney,
}: ReturnType<typeof createI18n>): SuDataTableColumn<Transaction>[] {
  const categoryLabel = (category: TransactionCategory) => {
    const known = TRANSACTION_CATEGORIES.find((item) => item.value === category)
    return known ? t(known.label) : category
  }

  return [
    {
      id: 'date',
      header: t('Date'),
      cellClassName: 'whitespace-nowrap text-muted-foreground',
      render: (tx) => formatDate(tx.date),
    },
    {
      id: 'category',
      header: t('Category'),
      cellClassName: 'whitespace-nowrap',
      render: (tx) => <Badge variant="outline">{categoryLabel(tx.category)}</Badge>,
    },
    {
      id: 'description',
      header: t('Description'),
      cellClassName: 'text-foreground',
      render: (tx) => tx.description,
    },
    {
      id: 'amount',
      header: t('Amount'),
      align: 'right',
      render: (tx) => (
        <span
          className={`whitespace-nowrap font-medium tabular-nums ${
            tx.amount_cents < 0 ? 'text-destructive' : 'text-foreground'
          }`}
        >
          {formatMoney(tx.amount_cents)}
        </span>
      ),
    },
  ]
}
