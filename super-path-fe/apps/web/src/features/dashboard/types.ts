import type { AccountTotals } from '@/features/transactions/types'
import type { CentsAmount, IsoDateString, ResourceId } from '@/types'

export interface StatementPeriod {
  start: IsoDateString
  end: IsoDateString
}

export interface AccountSummaryData {
  uuid: ResourceId
  fund_name: string
  member_name: string
  statement_period: StatementPeriod
  opening_balance_cents: CentsAmount
  closing_balance_cents: CentsAmount
  totals: AccountTotals
}
