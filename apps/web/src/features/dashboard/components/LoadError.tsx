'use client'

import { useTransition } from 'react'
import { useRouter } from 'next/navigation'

export function LoadError() {
  const { t } = useI18n()
  const router = useRouter()
  const [pending, startTransition] = useTransition()

  return (
    <SuAlert
      tone="error"
      message={t('Unable to load your account.')}
      action={
        <Button
          variant="outline"
          disabled={pending}
          onClick={() => startTransition(() => router.refresh())}
        >
          {t('Try again')}
        </Button>
      }
    />
  )
}
