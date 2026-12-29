import type { Metadata } from 'next'
import { Suspense } from 'react'
import { SuLoading, SuPageHeader } from '@superpath/ui'
import { ImportList } from '@/features/imports/components/ImportList'
import { UploadForm } from '@/features/imports/components/UploadForm'
import { getI18n } from '@/lib/i18n-server'

export async function generateMetadata(): Promise<Metadata> {
  const { t } = await getI18n()
  return { title: t('Statements') }
}

export default async function ImportsPage() {
  const { t } = await getI18n()
  return (
    <>
      <SuPageHeader
        eyebrow={t('Statements')}
        title={t('Import a statement')}
        description={t(
          'Upload a superannuation statement, check what was read from it, then add it to your account.',
        )}
      />
      <UploadForm />
      <section className="space-y-4">
        <SuPageHeader as="h2" title={t('Your imports')} />
        <Suspense
          fallback={<SuLoading label={t('Loading your statements…')} className="h-40" />}
        >
          <ImportList />
        </Suspense>
      </section>
    </>
  )
}
