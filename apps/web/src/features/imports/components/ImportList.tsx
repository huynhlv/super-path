import Link from 'next/link'
import { LoadError } from '@/features/dashboard/components/LoadError'
import { listImports } from '../server/api'
import type { ImportSummary } from '../types'
import { ImportStatusBadge } from './ImportStatusBadge'

export async function ImportList() {
  const { t, formatDateTime } = await getI18n()
  const result = await listImports()
  if (!result.ok) {
    return (
      <LoadError message={result.detail ?? t('Unable to load your statements.')} />
    )
  }

  const columns: SuDataTableColumn<ImportSummary>[] = [
    {
      id: 'file',
      header: t('File'),
      cellClassName: 'min-w-40 whitespace-normal wrap-anywhere',
      render: (item) => (
        <>
          <Link
            href={`/imports/${item.public_id}`}
            className="font-medium underline underline-offset-4"
          >
            {item.original_filename}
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
      id: 'uploaded',
      header: t('Uploaded'),
      cellClassName: 'whitespace-nowrap text-muted-foreground',
      render: (item) => formatDateTime(item.created_at),
    },
  ]

  return (
    <SuDataTable
      caption={t('Your imports')}
      columns={columns}
      data={result.data}
      getRowKey={(item) => item.public_id}
      emptyTitle={t('No statements imported yet')}
      emptyDescription={t('Upload a statement PDF to get started.')}
    />
  )
}
