import { SuAlert, SuDataTable, SuPageHeader, SuStatCard } from '@superpath/ui'
import { STATUS_LABELS } from '@/features/imports/constants'
import type { ImportStatus } from '@/features/imports/types'
import { getI18n } from '@/lib/i18n-server'
import { getOverview } from '../server/api'
import { AdminError } from './AdminError'

const STATUSES: ImportStatus[] = [
  'queued',
  'processing',
  'review_required',
  'failed',
  'confirmed',
  'discarded',
]

export async function OverviewSection() {
  const { t, formatDateTime } = await getI18n()
  const result = await getOverview()
  if (!result.ok) return <AdminError status={result.status} />
  const { counts, failures, waiting_since, worker_delayed } = result.data

  return (
    <>
      {worker_delayed && waiting_since && (
        <SuAlert
          tone="warning"
          message={t(
            'Imports have been waiting since {{date}}. Check that the import worker is running.',
            { date: formatDateTime(waiting_since) },
          )}
        />
      )}
      <section
        aria-label={t('Imports by status')}
        className="grid grid-cols-2 gap-4 sm:grid-cols-3 lg:grid-cols-6"
      >
        {STATUSES.map((status) => (
          <SuStatCard
            key={status}
            label={t(STATUS_LABELS[status])}
            value={String(counts[status])}
            tone={status === 'failed' && counts.failed > 0 ? 'negative' : 'default'}
          />
        ))}
      </section>
      {failures.length > 0 && (
        <section className="space-y-4">
          <SuPageHeader as="h2" title={t('Why imports failed')} />
          <SuDataTable
            caption={t('Why imports failed')}
            columns={[
              {
                id: 'reason',
                header: t('Reason'),
                cellClassName: 'whitespace-normal',
                render: (failure) => failure.message,
              },
              {
                id: 'count',
                header: t('Imports'),
                align: 'right',
                cellClassName: 'tabular-nums',
                render: (failure) => String(failure.count),
              },
            ]}
            data={failures}
            getRowKey={(failure) => failure.code}
            emptyTitle=""
          />
        </section>
      )}
    </>
  )
}
