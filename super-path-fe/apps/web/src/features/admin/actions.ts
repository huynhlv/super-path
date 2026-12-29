'use server'

import type { CursorPage } from '@/lib/paging'
import { listAllImports, listAuditEvents } from './server/api'
import type { AdminImport, AuditTrailEvent, ImportView } from './types'

export async function loadImports(
  view: ImportView,
  cursor: string,
): Promise<CursorPage<AdminImport> | null> {
  const result = await listAllImports(view, cursor)
  return result.ok ? result.data : null
}

export async function loadAuditEvents(
  cursor: string,
): Promise<CursorPage<AuditTrailEvent> | null> {
  const result = await listAuditEvents(cursor)
  return result.ok ? result.data : null
}
