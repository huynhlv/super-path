import type { MessageKey } from '@/lib/i18n'
import type { ImportStatus, StatementField } from './types'

/** The API enforces its own limit; this one saves a wasted upload. */
export const MAX_UPLOAD_BYTES = 5 * 1024 * 1024

export const STATUS_LABELS: Record<ImportStatus, MessageKey> = {
  queued: 'Queued',
  processing: 'Processing',
  review_required: 'Review required',
  confirmed: 'Confirmed',
  failed: 'Failed',
  discarded: 'Discarded',
}

export const STATEMENT_FIELDS: {
  name: StatementField
  label: MessageKey
  kind: 'text' | 'date' | 'money'
}[] = [
  { name: 'fund_name', label: 'Fund name', kind: 'text' },
  { name: 'period_start', label: 'Period start', kind: 'date' },
  { name: 'period_end', label: 'Period end', kind: 'date' },
  { name: 'opening_balance_cents', label: 'Opening balance', kind: 'money' },
  { name: 'closing_balance_cents', label: 'Closing balance', kind: 'money' },
  { name: 'employer_contributions_cents', label: 'Employer contributions', kind: 'money' },
  { name: 'employee_contributions_cents', label: 'Employee contributions', kind: 'money' },
  { name: 'investment_earnings_cents', label: 'Investment earnings', kind: 'money' },
  { name: 'fees_cents', label: 'Fees', kind: 'money' },
  { name: 'insurance_cents', label: 'Insurance premiums', kind: 'money' },
]
