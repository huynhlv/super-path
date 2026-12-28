import type { Metadata } from 'next'
import Link from 'next/link'
import { notFound } from 'next/navigation'
import { AdminError } from '@/features/admin/components/AdminError'
import { ImportDiagnosis } from '@/features/admin/components/ImportDiagnosis'
import { getAnyImport } from '@/features/admin/server/api'
import { ImportStatusBadge } from '@/features/imports/components/ImportStatusBadge'

export async function generateMetadata(): Promise<Metadata> {
  const { t } = await getI18n()
  return { title: t('Import details') }
}

export default async function AdminImportPage({
  params,
}: PageProps<'/admin/imports/[id]'>) {
  const { t } = await getI18n()
  const result = await getAnyImport((await params).id)
  if (!result.ok) {
    if (result.status === 404) notFound()
    return <AdminError status={result.status} />
  }

  const item = result.data
  return (
    <>
      <div className="space-y-3">
        <Link
          href="/admin"
          className="text-sm text-muted-foreground underline-offset-4 hover:underline"
        >
          {t('Back to all imports')}
        </Link>
        <SuPageHeader
          className="wrap-anywhere"
          title={t('Import {{id}}', { id: item.public_id })}
          actions={<ImportStatusBadge status={item.status} />}
        />
      </div>
      <ImportDiagnosis item={item} />
    </>
  )
}
