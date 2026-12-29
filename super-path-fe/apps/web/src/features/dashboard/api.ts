import 'server-only'
import { cache } from 'react'
import { memberApi } from '@/features/auth/server/member-api'
import { withQuery } from '@/lib/paging'
import type { CursorPage } from '@/lib/paging'
import type { AccountSummaryData, Transaction, TransactionCategory } from './types'

export const getAccount = cache(() => memberApi<AccountSummaryData>('/member/account/'))

export const getTransactions = cache(
  (category?: TransactionCategory, cursor?: string) =>
    memberApi<CursorPage<Transaction>>(
      withQuery('/member/transactions/', { category, cursor }),
    ),
)
