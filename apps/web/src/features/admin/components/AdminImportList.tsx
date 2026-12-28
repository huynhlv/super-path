import Link from 'next/link'
import { ImportStatusBadge } from '@/features/imports/components/ImportStatusBadge'
import { listAllImports } from '../server/api'
import type { AdminImport, ImportView } from '../types'
import { AdminError } from './AdminError'
import { Pagination } from './Pagination'

export async function AdminImportList({ view, page }: { view: ImportView; page: number }) {
  const { t, formatDateTime } = await getI18n()
  const result = await listAllImports(view, page)
  if (!result.ok) return <AdminError status={result.status} />

  const columns: SuDataTableColumn<AdminImport>[] = [
    {
      id: 'import',
      header: t('Import'),
      cellClassName: 'min-w-40 whitespace-normal',
      render: (item) => (
        <>
          <Link
            href={`/admin/imports/${item.public_id}`}
            className="font-mono font-medium underline underline-offset-4"
          >
            {item.public_id}
          </Link>
          {item.failure && (
            <p className="mt-1 text-xs text-muted-foreground">{item.failure.message}</p>
          )}
        </>
      ),
    },
    {
      id: 'status',
      header: t('Status'),
      render: (item) => <ImportStatusBadge status={item.status} />,
    },
    {
      id: 'member',
      header: t('Member reference'),
      cellClassName: 'font-mono text-xs text-muted-foreground',
      // Enough to tell members apart; the import's own page shows all of it.
      render: (item) => item.member_reference.slice(0, 8),
    },
    {
      id: 'attempts',
      header: t('Attempts'),
      align: 'right',
      cellClassName: 'tabular-nums',
      render: (item) => String(item.attempts),
    },
    {
      id: 'uploaded',
      header: t('Uploaded'),
      cellClassName: 'text-muted-foreground',
      render: (item) => formatDateTime(item.created_at),
    },
    {
      id: 'updated',
      header: t('Last change'),
      cellClassName: 'text-muted-foreground',
      render: (item) => formatDateTime(item.updated_at),
    },
  ]

  return (
    <>
      <SuDataTable
        caption={t('Imports')}
        columns={columns}
        data={result.data.results}
        getRowKey={(item) => item.public_id}
        emptyTitle={t('No imports here')}
        emptyDescription={t('There are no imports with this status.')}
      />
      <Pagination
        page={result.data.page}
        pages={result.data.pages}
        hrefFor={(target) => `/admin?view=${view}&page=${target}`}
      />
    </>
  )
}
