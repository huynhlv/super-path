import Link from 'next/link'
import { listAuditEvents } from '../server/api'
import type { AuditTrailEvent } from '../types'
import { AdminError } from './AdminError'
import { auditColumns } from './audit-columns'
import { Pagination } from './Pagination'

export async function AuditList({ page }: { page: number }) {
  const i18n = await getI18n()
  const { t } = i18n
  const result = await listAuditEvents(page)
  if (!result.ok) return <AdminError status={result.status} />
  const { results, pages, page: current } = result.data

  const columns: SuDataTableColumn<AuditTrailEvent & { key: string }>[] = [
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
    <>
      <SuDataTable
        caption={t('Audit history')}
        columns={columns}
        // Events have no public identifier, and the order never changes.
        data={results.map((event, index) => ({ ...event, key: String(index) }))}
        getRowKey={(event) => event.key}
        emptyTitle={t('Nothing has happened yet')}
      />
      <Pagination
        page={current}
        pages={pages}
        hrefFor={(target) => `/admin/audit?page=${target}`}
      />
    </>
  )
}
