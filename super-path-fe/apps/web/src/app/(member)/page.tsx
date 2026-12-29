import type { Metadata } from 'next'
import { Suspense } from 'react'
import { SuLoading } from '@superpath/ui'
import { AccountSection } from '@/features/dashboard/components/AccountSection'
import { TransactionSection } from '@/features/dashboard/components/TransactionSection'
import { readCategory } from '@/features/transactions/constants'
import { getI18n } from '@/lib/i18n-server'

export async function generateMetadata(): Promise<Metadata> {
  const { t } = await getI18n()
  return { title: t('Account') }
}

/** The sections load in parallel, and each appears as soon as it is ready. */
export default async function DashboardPage({ searchParams }: PageProps<'/'>) {
  const [{ t }, query] = await Promise.all([getI18n(), searchParams])
  return (
    <>
      <Suspense fallback={<SuLoading label={t('Loading your account…')} className="h-80" />}>
        <AccountSection />
      </Suspense>
      <Suspense
        fallback={<SuLoading label={t('Loading your transactions…')} className="h-96" />}
      >
        <TransactionSection category={readCategory(query.category)} />
      </Suspense>
    </>
  )
}
