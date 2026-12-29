import type { SuDataTableColumn } from '@superpath/ui'
import type { createI18n } from '@/lib/i18n'
import type { AuditEvent } from '../types'

/** What happened, who did it, and when. */
export function auditColumns({
  t,
  formatDateTime,
}: ReturnType<typeof createI18n>): SuDataTableColumn<AuditEvent>[] {
  return [
    {
      id: 'event',
      header: t('Event'),
      cellClassName: 'min-w-48 whitespace-normal',
      render: (event) => (
        <>
          {event.label}
          {event.note && (
            <p className="mt-0.5 text-xs text-muted-foreground">{event.note}</p>
          )}
        </>
      ),
    },
    {
      id: 'actor',
      header: t('Done by'),
      render: (event) => (event.by_member ? t('Member') : t('SuperPath')),
    },
    {
      id: 'time',
      header: t('Time'),
      cellClassName: 'text-muted-foreground',
      render: (event) => (
        <time dateTime={event.created_at}>{formatDateTime(event.created_at)}</time>
      ),
    },
  ]
}
