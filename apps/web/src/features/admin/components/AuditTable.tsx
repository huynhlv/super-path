'use client'

import Link from 'next/link'
import { ScrollTable } from '@/features/paging/ScrollTable'
import type { CursorPage } from '@/lib/paging'
import { loadAuditEvents } from '../actions'
import type { AuditTrailEvent } from '../types'
import { auditColumns } from './audit-columns'

export function AuditTable({ firstPage }: { firstPage: CursorPage<AuditTrailEvent> }) {
  const i18n = useI18n()
  const { t } = i18n

  const columns: SuDataTableColumn<AuditTrailEvent>[] = [
    {
      id: 'import',
      header: t('Import'),
      render: (event) => (
        <Link
          href={`/admin/imports/${event.import_id}`}
          className="font-mono underline underline-offset-4"
        >
          {event.import_id}
        </Link>
      ),
    },
    ...auditColumns(i18n),
  ]

  return (
    <ScrollTable
      className="max-h-[max(20rem,calc(100dvh-18rem))]"
      caption={t('Audit history')}
      columns={columns}
      firstPage={firstPage}
      loadPage={loadAuditEvents}
      // Events have no public identifier, and rows are only ever added at the end.
      getRowKey={(_event, index) => String(index)}
      emptyTitle={t('Nothing has happened yet')}
    />
  )
}
