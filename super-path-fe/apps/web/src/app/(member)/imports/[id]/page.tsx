import type { Metadata } from 'next'
import Link from 'next/link'
import { notFound } from 'next/navigation'
import { SuAlert, SuPageHeader } from '@superpath/ui'
import { LoadError } from '@/features/dashboard/components/LoadError'
import { ConfirmedValues } from '@/features/imports/components/ConfirmedValues'
import { ImportActions } from '@/features/imports/components/ImportActions'
import { ImportHistory } from '@/features/imports/components/ImportHistory'
import { ImportProgress } from '@/features/imports/components/ImportProgress'
import { ImportStatusBadge } from '@/features/imports/components/ImportStatusBadge'
import { ReviewForm } from '@/features/imports/components/ReviewForm'
import { getImport } from '@/features/imports/server/api'
import { isReviewable } from '@/features/imports/types'
import type { ImportDetail } from '@/features/imports/types'
import { getI18n } from '@/lib/i18n-server'

async function ImportBody({ item }: { item: ImportDetail }) {
  const { t } = await getI18n()
  if (isReviewable(item)) return <ReviewForm item={item} />
  switch (item.status) {
    case 'queued':
    case 'processing':
      return <ImportProgress />
    case 'failed':
      return (
        <SuAlert
          tone="error"
          message={item.failure?.message ?? t('Something went wrong. Please try again.')}
        />
      )
    case 'confirmed':
      return <ConfirmedValues item={item} />
    default:
      return (
        <SuAlert message={t('This import was discarded and its PDF was deleted.')} />
      )
  }
}

export async function generateMetadata(): Promise<Metadata> {
  const { t } = await getI18n()
  return { title: t('Review a statement') }
}

export default async function ImportPage({ params }: PageProps<'/imports/[id]'>) {
  const { t, formatDateTime } = await getI18n()
  // Not streamed, so that an unknown import is answered with a real 404.
  const result = await getImport((await params).id)
  if (!result.ok) {
    if (result.status === 404) notFound()
    return <LoadError message={t('Unable to load this import.')} />
  }

  const item = result.data
  return (
    <>
      <div className="space-y-3">
        <Link
          href="/imports"
          className="text-sm text-muted-foreground underline-offset-4 hover:underline"
        >
          {t('Back to statements')}
        </Link>
        <SuPageHeader
          className="wrap-anywhere"
          title={item.original_filename}
          description={t('Uploaded {{date}}', { date: formatDateTime(item.created_at) })}
          actions={<ImportStatusBadge status={item.status} />}
        />
      </div>
      <ImportBody item={item} />
      <ImportActions uuid={item.uuid} status={item.status} />
      <ImportHistory events={item.events} />
    </>
  )
}
