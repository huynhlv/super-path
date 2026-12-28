import type { TransactionCategory } from '@/features/dashboard/types'
import type { CentsAmount, IsoDateString, ResourceId } from '@/types'

export type ImportStatus =
  | 'queued'
  | 'processing'
  | 'review_required'
  | 'confirmed'
  | 'failed'
  | 'discarded'

export type Confidence = 'high' | 'medium' | 'low'

export type MoneyField =
  | 'opening_balance_cents'
  | 'closing_balance_cents'
  | 'employer_contributions_cents'
  | 'employee_contributions_cents'
  | 'investment_earnings_cents'
  | 'fees_cents'
  | 'insurance_cents'
export type TextField = 'fund_name' | 'period_start' | 'period_end'
export type StatementField = TextField | MoneyField

export interface StatementTransaction {
  date: IsoDateString | null
  category: TransactionCategory | null
  description: string
  amount_cents: CentsAmount | null
}

/** Null means the value is not known. It is never shown as zero. */
export type StatementValues = Record<TextField, string | null> &
  Record<MoneyField, CentsAmount | null> & { transactions: StatementTransaction[] }

/** What the PDF says, exactly as printed. */
export interface ExtractedValues {
  fields: Record<
    StatementField,
    { raw: string | null; confidence: Confidence; warnings: string[] }
  >
  unread_rows: string[]
}

export interface ImportIssue {
  key: string
  severity: 'error' | 'warning'
  /** A statement field, or a path such as `transactions.3.date`. */
  field: string
  message: string
}

export interface ImportSummary {
  public_id: ResourceId
  status: ImportStatus
  original_filename: string
  created_at: string
  failure: { code: string; message: string } | null
}

export interface ImportEvent {
  type: string
  label: string
  by_member: boolean
  created_at: string
}

export interface ImportDetail extends ImportSummary {
  revision: number
  extracted: ExtractedValues | null
  reviewed: StatementValues | null
  issues: ImportIssue[]
  events: ImportEvent[]
}

export type ReviewableImport = ImportDetail & {
  extracted: ExtractedValues
  reviewed: StatementValues
}

export function isReviewable(item: ImportDetail): item is ReviewableImport {
  return item.status === 'review_required' && !!item.extracted && !!item.reviewed
}
