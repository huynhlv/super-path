'use client'

import { useState, useTransition } from 'react'
import { Button, SuAlert } from '@superpath/ui'
import { useI18n } from '@/lib/i18n-client'
import { useLoading } from '@/lib/loading-client'
import { discardAction, retryAction } from '../actions'
import type { ImportStatus } from '../types'

export interface ImportActionsProps {
  uuid: string
  status: ImportStatus
}

/** Ways out of an import that is not finished. */
export function ImportActions({ uuid, status }: ImportActionsProps) {
  const { t } = useI18n()
  const [asking, setAsking] = useState(false)
  const [error, setError] = useState('')
  const [pending, startTransition] = useTransition()
  useLoading(pending)

  if (status === 'confirmed' || status === 'discarded') return null

  const run = (action: typeof retryAction) =>
    startTransition(async () => {
      setError((await action(uuid)).error)
    })

  return (
    <section aria-label={t('Import actions')} className="space-y-3">
      {error && <SuAlert tone="error" message={error} />}
      <div className="flex flex-wrap items-center gap-3">
        {status === 'failed' && (
          <Button size="lg" disabled={pending} onClick={() => run(retryAction)}>
            {t('Try again')}
          </Button>
        )}
        {asking ? (
          <>
            <p role="status" className="text-sm">
              {t('Discard this import and delete its PDF?')}
            </p>
            <Button
              variant="destructive"
              size="lg"
              disabled={pending}
              autoFocus
              onClick={() => run(discardAction)}
            >
              {t('Discard')}
            </Button>
            <Button
              variant="outline"
              size="lg"
              disabled={pending}
              onClick={() => setAsking(false)}
            >
              {t('Keep')}
            </Button>
          </>
        ) : (
          <Button variant="outline" size="lg" onClick={() => setAsking(true)}>
            {t('Discard import')}
          </Button>
        )}
      </div>
    </section>
  )
}
