import type { ImportDetail, StatementValues } from '@/lib/api-schema'

export type {
  ImportDetail,
  ImportEvent,
  ImportStatus,
  ImportSummary,
  Issue as ImportIssue,
  StatementValues,
} from '@/lib/api-schema'

export type TextField = 'fund_name' | 'period_start' | 'period_end'
export type MoneyField = Exclude<keyof StatementValues, TextField | 'transactions'>
export type StatementField = TextField | MoneyField

/** What the PDF says, exactly as printed. */
export type ExtractedValues = NonNullable<ImportDetail['extracted']>
export type Confidence = ExtractedValues['fields'][string]['confidence']

export type ReviewableImport = ImportDetail & {
  extracted: ExtractedValues
  reviewed: StatementValues
}

export function isReviewable(item: ImportDetail): item is ReviewableImport {
  return item.status === 'review_required' && !!item.extracted && !!item.reviewed
}
