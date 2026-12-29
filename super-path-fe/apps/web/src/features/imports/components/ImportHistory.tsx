import { SuPageHeader } from '@superpath/ui'
import { getI18n } from '@/lib/i18n-server'
import type { ImportEvent } from '../types'

export async function ImportHistory({ events }: { events: ImportEvent[] }) {
  const { t, formatDateTime } = await getI18n()
  return (
    <section className="space-y-4">
      <SuPageHeader as="h2" title={t('History')} />
      <ol className="divide-y divide-border rounded-xl border border-border bg-card text-sm">
        {events.map((event, index) => (
          <li key={index} className="flex flex-wrap justify-between gap-x-4 px-4 py-2.5">
            <span>
              {event.label}
              <span className="text-muted-foreground">
                {' · '}
                {event.by_member ? t('You') : t('SuperPath')}
              </span>
            </span>
            <time dateTime={event.created_at} className="text-muted-foreground">
              {formatDateTime(event.created_at)}
            </time>
          </li>
        ))}
      </ol>
    </section>
  )
}
