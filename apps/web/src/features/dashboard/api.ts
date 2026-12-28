import 'server-only'
import { cache } from 'react'
import { memberApi } from '@/features/auth/server/member-api'
import type { AccountSummaryData, Transaction } from './types'

export const getAccount = cache(() => memberApi<AccountSummaryData>('/member/account/'))

export const getTransactions = cache(() =>
  memberApi<Transaction[]>('/member/transactions/'),
)
