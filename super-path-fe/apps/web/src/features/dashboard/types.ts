import type { CentsAmount, IsoDateString, ResourceId } from '@/types'

export type TransactionCategory =
  | 'employer_contribution'
  | 'employee_contribution'
  | 'investment_earning'
  | 'fee'
  | 'insurance'

export interface StatementPeriod {
  start: IsoDateString
  end: IsoDateString
}

export interface AccountTotals {
  employer_contributions_cents: CentsAmount
  employee_contributions_cents: CentsAmount
  investment_earnings_cents: CentsAmount
  fees_cents: CentsAmount
  insurance_cents: CentsAmount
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

export interface Transaction {
  uuid: ResourceId
  date: IsoDateString
  category: TransactionCategory
  description: string
  amount_cents: CentsAmount
}
