import type {
  Confidence,
  ImportEvent,
  ImportStatus,
  ImportSummary,
  StatementField,
} from '@/features/imports/types'
import type { ResourceId } from '@/types'

export type ImportView = 'all' | 'failed' | 'incomplete' | 'confirmed' | 'discarded'

export interface Overview {
  counts: Record<ImportStatus, number>
  failures: { code: string; message: string; count: number }[]
  waiting_since: string | null
  worker_delayed: boolean
}

export interface Paged<T> {
  count: number
  page: number
  pages: number
  results: T[]
}

/** Never holds a name, a file name, or anything read from the statement. */
export interface AdminImport
  extends Pick<ImportSummary, 'public_id' | 'status' | 'failure' | 'created_at'> {
  member_reference: ResourceId
  attempts: number
  updated_at: string
}

export interface AuditEvent extends ImportEvent {
  note: string
}

export interface AuditTrailEvent extends AuditEvent {
  import_id: ResourceId
}

export interface AdminImportDetail extends AdminImport {
  size_bytes: number
  processing_started_at: string | null
  file_stored: boolean
  extraction: {
    fields: { name: StatementField; found: boolean; confidence: Confidence }[]
    transactions: number
    unread_rows: number
  } | null
  open_issues: { errors: number; warnings: number }
  /** Null without permission to see the audit history. */
  events: AuditEvent[] | null
}
