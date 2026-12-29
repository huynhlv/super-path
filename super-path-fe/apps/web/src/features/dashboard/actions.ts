'use server'

import type { Transaction, TransactionCategory } from '@/features/transactions/types'
import type { CursorPage } from '@/lib/paging'
import { getTransactions } from './server/api'

export async function loadTransactions(
  category: TransactionCategory | undefined,
  cursor: string,
): Promise<CursorPage<Transaction> | null> {
  const result = await getTransactions(category, cursor)
  return result.ok ? result.data : null
}
