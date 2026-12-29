import type { CentsAmount, IsoDateString, ResourceId } from '@/types'

export type TransactionCategory =
  | 'employer_contribution'
  | 'employee_contribution'
  | 'investment_earning'
  | 'fee'
  | 'insurance'

export interface Transaction {
  uuid: ResourceId
  date: IsoDateString
  category: TransactionCategory
  description: string
  amount_cents: CentsAmount
}

/** The sum of each category over one period. */
export interface AccountTotals {
  employer_contributions_cents: CentsAmount
  employee_contributions_cents: CentsAmount
  investment_earnings_cents: CentsAmount
  fees_cents: CentsAmount
  insurance_cents: CentsAmount
}
