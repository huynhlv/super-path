import type { Metadata } from 'next'
import { Suspense } from 'react'
import { AuditList } from '@/features/admin/components/AuditList'
import { readPage } from '@/features/admin/constants'

export async function generateMetadata(): Promise<Metadata> {
  const { t } = await getI18n()
  return { title: t('Audit history') }
}

export default async function AuditPage({ searchParams }: PageProps<'/admin/audit'>) {
  const [{ t }, query] = await Promise.all([getI18n(), searchParams])
  const page = readPage(query.page)
  return (
    <>
      <SuPageHeader
        eyebrow={t('Administration')}
        title={t('Audit history')}
        description={t('Every step of every import, newest first. Entries cannot be changed.')}
      />
      <Suspense
        key={page}
        fallback={<SuLoading label={t('Loading…')} className="h-96" />}
      >
        <AuditList page={page} />
      </Suspense>
    </>
  )
}
