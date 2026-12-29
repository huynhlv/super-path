'use client'

import { useTransition } from 'react'
import { useRouter } from 'next/navigation'
import { Button, SuAlert } from '@superpath/ui'
import { useI18n } from '@/lib/i18n-client'
import { useLoading } from '@/lib/loading-client'

export function LoadError({ message }: { message: string }) {
  const { t } = useI18n()
  const router = useRouter()
  const [pending, startTransition] = useTransition()
  useLoading(pending)

  return (
    <SuAlert
      tone="error"
      message={message}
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
