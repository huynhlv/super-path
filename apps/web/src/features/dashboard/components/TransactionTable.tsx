'use client'

import { TRANSACTION_CATEGORIES } from '../constants'
import type { Transaction, TransactionCategory } from '../types'

export interface TransactionTableProps {
  transactions: Transaction[]
}

export function TransactionTable({ transactions }: TransactionTableProps) {
  const { t, formatDate, formatMoney } = useI18n()
  const categoryLabel = (category: TransactionCategory) => {
    const known = TRANSACTION_CATEGORIES.find((item) => item.value === category)
    return known ? t(known.label) : category
  }

  const columns: SuDataTableColumn<Transaction>[] = [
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

  return (
    <SuDataTable
      caption={t('Transactions')}
      columns={columns}
      data={transactions}
      getRowKey={(tx) => tx.uuid}
      emptyTitle={t('No transactions found')}
      emptyDescription={t('There are no transactions for this filter.')}
    />
  )
}
