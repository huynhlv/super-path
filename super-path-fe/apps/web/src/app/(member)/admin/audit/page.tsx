import type { Metadata } from 'next'
import { Suspense } from 'react'
import { SuLoading, SuPageHeader } from '@superpath/ui'
import { AuditList } from '@/features/admin/components/AuditList'
import { getI18n } from '@/lib/i18n-server'

export async function generateMetadata(): Promise<Metadata> {
  const { t } = await getI18n()
  return { title: t('Audit history') }
}

export default async function AuditPage() {
  const { t } = await getI18n()
  return (
    <>
      <SuPageHeader
        eyebrow={t('Administration')}
        title={t('Audit history')}
        description={t('Every step of every import, newest first. Entries cannot be changed.')}
      />
      <Suspense fallback={<SuLoading label={t('Loading…')} className="h-96" />}>
        <AuditList />
      </Suspense>
    </>
  )
}
