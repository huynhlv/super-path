'use client'

import { Badge } from '@superpath/ui'
import { useI18n } from '@/lib/i18n-client'
import { STATUS_LABELS } from '../constants'
import type { ImportStatus } from '../types'

const CLASS: Partial<Record<ImportStatus, string>> = {
  review_required: 'border-amber-500/30 bg-amber-500/10 text-amber-800 dark:text-amber-200',
  confirmed:
    'border-emerald-500/30 bg-emerald-500/10 text-emerald-800 dark:text-emerald-200',
  failed: 'border-destructive/30 bg-destructive/10 text-destructive',
}

export function ImportStatusBadge({ status }: { status: ImportStatus }) {
  const { t } = useI18n()
  return (
    <Badge variant="outline" className={CLASS[status]}>
      {t(STATUS_LABELS[status])}
    </Badge>
  )
}
