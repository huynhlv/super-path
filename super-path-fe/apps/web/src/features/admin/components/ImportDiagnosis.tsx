import { Card, CardContent, SuAlert, SuDataTable, SuPageHeader } from '@superpath/ui'
import { STATEMENT_FIELDS } from '@/features/imports/constants'
import type { Confidence } from '@/features/imports/types'
import type { MessageKey } from '@/lib/i18n'
import { getI18n } from '@/lib/i18n-server'
import type { AdminImportDetail } from '../types'
import { auditColumns } from './audit-columns'

const CONFIDENCE_LABELS: Record<Confidence, MessageKey> = {
  high: 'High confidence',
  medium: 'Medium confidence',
  low: 'Low confidence',
}

export async function ImportDiagnosis({ item }: { item: AdminImportDetail }) {
  const i18n = await getI18n()
  const { t, formatDateTime } = i18n
  const { extraction, open_issues, events } = item

  const facts: [MessageKey, string][] = [
    ['Member reference', item.member_reference],
    ['Uploaded', formatDateTime(item.created_at)],
    ['Last change', formatDateTime(item.updated_at)],
    ['Attempts', String(item.attempts)],
    [
      'Last processing started',
      item.processing_started_at ? formatDateTime(item.processing_started_at) : '–',
    ],
    ['File size', `${Math.max(1, Math.round(item.size_bytes / 1024))} KB`],
    ['PDF', item.file_stored ? t('Stored privately') : t('Deleted')],
  ]
  if (item.status === 'review_required') {
    facts.push(
      ['Values the member must correct', String(open_issues.errors)],
      ['Warnings the member must check', String(open_issues.warnings)],
    )
  }

  return (
    <>
      {item.failure && <SuAlert tone="error" message={item.failure.message} />}

      <section className="space-y-4">
        <SuPageHeader as="h2" title={t('Processing')} />
        <Card>
          <CardContent>
            <dl className="grid gap-x-6 gap-y-4 sm:grid-cols-2 lg:grid-cols-3">
              {facts.map(([label, value]) => (
                <div key={label}>
                  <dt className="text-xs text-muted-foreground">{t(label)}</dt>
                  <dd className="wrap-anywhere">{value}</dd>
                </div>
              ))}
            </dl>
          </CardContent>
        </Card>
      </section>

      {extraction && (
        <section className="space-y-4">
          <SuPageHeader
            as="h2"
            title={t('What was read from the PDF')}
            description={t(
              'Transactions: {{transactions}}. Lines that could not be read: {{unread}}. The values themselves are only visible to the member.',
              {
                transactions: String(extraction.transactions),
                unread: String(extraction.unread_rows),
              },
            )}
          />
          <SuDataTable
            caption={t('What was read from the PDF')}
            columns={[
              {
                id: 'field',
                header: t('Detail'),
                render: (field) => {
                  const known = STATEMENT_FIELDS.find(({ name }) => name === field.name)
                  return known ? t(known.label) : field.name
                },
              },
              {
                id: 'result',
                header: t('Result'),
                render: (field) =>
                  field.found ? t(CONFIDENCE_LABELS[field.confidence]) : t('Not found'),
              },
            ]}
            data={extraction.fields}
            getRowKey={(field) => field.name}
            emptyTitle=""
          />
        </section>
      )}

      <section className="space-y-4">
        <SuPageHeader as="h2" title={t('Audit history')} />
        {events ? (
          <SuDataTable
            caption={t('Audit history')}
            columns={auditColumns(i18n)}
            data={events}
            getRowKey={(event) => String(events.indexOf(event))}
            emptyTitle={t('Nothing has happened yet')}
          />
        ) : (
          <SuAlert message={t('Your role does not include the audit history.')} />
        )}
      </section>
    </>
  )
}
