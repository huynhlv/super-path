'use client'

import Link from 'next/link'
import type { SuDataTableColumn } from '@superpath/ui'
import { ScrollTable } from '@/features/paging/ScrollTable'
import { useI18n } from '@/lib/i18n-client'
import type { CursorPage } from '@/lib/paging'
import { shortUuid } from '@/lib/uuid'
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
          {shortUuid(event.import_id)}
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
      // The API returns no identifier for events, and rows are only ever added at the end.
      getRowKey={(_event, index) => String(index)}
      emptyTitle={t('Nothing has happened yet')}
    />
  )
}
