'use client'

import { useCallback } from 'react'
import { ScrollTable } from '@/components/ScrollTable'
import { transactionColumns } from '@/features/transactions/components/transaction-columns'
import type { Transaction, TransactionCategory } from '@/features/transactions/types'
import { useI18n } from '@/lib/i18n-client'
import type { CursorPage } from '@/lib/paging'
import { loadTransactions } from '../actions'

export interface AccountTransactionTableProps {
  category?: TransactionCategory
  firstPage: CursorPage<Transaction>
}

/** The account's whole history, loaded as the member scrolls. */
export function AccountTransactionTable({
  category,
  firstPage,
}: AccountTransactionTableProps) {
  const i18n = useI18n()
  const { t } = i18n
  const loadPage = useCallback(
    (cursor: string) => loadTransactions(category, cursor),
    [category],
  )
  return (
    <ScrollTable
      className="max-h-[max(20rem,calc(100dvh-36rem))]"
      caption={t('Transactions')}
      columns={transactionColumns(i18n)}
      firstPage={firstPage}
      loadPage={loadPage}
      getRowKey={(tx) => tx.uuid}
      emptyTitle={t('No transactions found')}
      emptyDescription={t('There are no transactions for this filter.')}
    />
  )
}
