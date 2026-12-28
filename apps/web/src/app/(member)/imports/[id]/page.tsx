import Link from 'next/link'
import { notFound, redirect } from 'next/navigation'
import { getAccessToken } from '@/features/auth/server/access'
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

export default async function ImportPage({ params }: PageProps<'/imports/[id]'>) {
  const { t, locale, formatDateTime } = await getI18n()
  const accessToken = await getAccessToken()
  const result = accessToken
    ? await getImport(accessToken, locale, (await params).id)
    : null

  if (result && !result.ok) {
    if (result.status === 401) redirect('/login?expired')
    if (result.status === 404) notFound()
  }
  if (!result?.ok) return <LoadError message={t('Unable to load this import.')} />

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
      <ImportActions publicId={item.public_id} status={item.status} />
      <ImportHistory events={item.events} />
    </>
  )
}
