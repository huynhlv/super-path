'use server'

import type { CursorPage } from '@/lib/paging'
import { getTransactions } from './api'
import type { Transaction, TransactionCategory } from './types'

export async function loadTransactions(
  category: TransactionCategory | undefined,
  cursor: string,
): Promise<CursorPage<Transaction> | null> {
  const result = await getTransactions(category, cursor)
  return result.ok ? result.data : null
}
