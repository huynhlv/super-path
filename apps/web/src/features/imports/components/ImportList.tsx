import Link from 'next/link'
import type { ImportSummary } from '../types'
import { ImportStatusBadge } from './ImportStatusBadge'

export async function ImportList({ imports }: { imports: ImportSummary[] }) {
  const { t, formatDateTime } = await getI18n()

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
    <section className="space-y-4">
      <SuPageHeader as="h2" title={t('Your imports')} />
      <SuDataTable
        caption={t('Your imports')}
        columns={columns}
        data={imports}
        getRowKey={(item) => item.public_id}
        emptyTitle={t('No statements imported yet')}
        emptyDescription={t('Upload a statement PDF to get started.')}
      />
    </section>
  )
}
