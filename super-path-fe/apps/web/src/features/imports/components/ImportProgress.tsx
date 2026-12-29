'use client'

import { useEffect } from 'react'
import { useRouter } from 'next/navigation'
import { SuAlert } from '@superpath/ui'
import { useI18n } from '@/lib/i18n-client'

const POLL_MS = 2_000

/** Shown while the import is queued or processing; reloads until it is not. */
export function ImportProgress() {
  const { t } = useI18n()
  const router = useRouter()

  useEffect(() => {
    const timer = setInterval(() => router.refresh(), POLL_MS)
    return () => clearInterval(timer)
  }, [router])

  return (
    <SuAlert
      message={t(
        'Your statement is being read. This page updates by itself, and you can safely leave it.',
      )}
    />
  )
}
