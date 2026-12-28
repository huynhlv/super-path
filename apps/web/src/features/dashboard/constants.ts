import type { AccountTotals, TransactionCategory } from './types'

export interface TransactionCategoryMeta {
  value: TransactionCategory
  label: MessageKey
  pluralLabel: MessageKey
  totalKey: keyof AccountTotals
  negative?: boolean
}

export const TRANSACTION_CATEGORIES: TransactionCategoryMeta[] = [
  {
    value: 'employer_contribution',
    label: 'Employer contribution',
    pluralLabel: 'Employer contributions',
    totalKey: 'employer_contributions_cents',
  },
  {
    value: 'employee_contribution',
    label: 'Employee contribution',
    pluralLabel: 'Employee contributions',
    totalKey: 'employee_contributions_cents',
  },
  {
    value: 'investment_earning',
    label: 'Investment earning',
    pluralLabel: 'Investment earnings',
    totalKey: 'investment_earnings_cents',
  },
  {
    value: 'fee',
    label: 'Fee',
    pluralLabel: 'Fees',
    totalKey: 'fees_cents',
    negative: true,
  },
  {
    value: 'insurance',
    label: 'Insurance premium',
    pluralLabel: 'Insurance premiums',
    totalKey: 'insurance_cents',
    negative: true,
  },
]
