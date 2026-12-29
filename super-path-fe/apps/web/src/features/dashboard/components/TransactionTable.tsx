'use client'

import { SuDataTable } from '@superpath/ui'
import { useI18n } from '@/lib/i18n-client'
import type { Transaction } from '../types'
import { transactionColumns } from './transaction-columns'

export interface TransactionTableProps {
  transactions: Transaction[]
}

/** A complete list of transactions, such as those of one statement. */
export function TransactionTable({ transactions }: TransactionTableProps) {
  const i18n = useI18n()
  const { t } = i18n
  return (
    <SuDataTable
      caption={t('Transactions')}
      columns={transactionColumns(i18n)}
      data={transactions}
      getRowKey={(tx) => tx.uuid}
      emptyTitle={t('No transactions found')}
      emptyDescription={t('There are no transactions for this filter.')}
    />
  )
}
