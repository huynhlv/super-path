import 'server-only'
import { cache } from 'react'
import type { Transaction, TransactionCategory } from '@/features/transactions/types'
import { memberApi } from '@/lib/member-api'
import { withQuery } from '@/lib/paging'
import type { CursorPage } from '@/lib/paging'
import type { AccountSummaryData } from '../types'

export const getAccount = cache(() => memberApi<AccountSummaryData>('/member/account/'))

export const getTransactions = cache(
  (category?: TransactionCategory, cursor?: string) =>
    memberApi<CursorPage<Transaction>>(
      withQuery('/member/transactions/', { category, cursor }),
    ),
)
