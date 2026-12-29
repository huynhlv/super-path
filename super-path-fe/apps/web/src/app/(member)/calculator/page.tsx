import type { Metadata } from 'next'
import { Suspense } from 'react'
import { SuAlert, SuLoading, SuPageHeader } from '@superpath/ui'
import { CalculatorSection } from '@/features/calculator/components/CalculatorSection'
import { getI18n } from '@/lib/i18n-server'

export async function generateMetadata(): Promise<Metadata> {
  const { t } = await getI18n()
  return { title: t('Retirement calculator') }
}

export default async function CalculatorPage() {
  const { t } = await getI18n()
  return (
    <>
      <SuPageHeader
        eyebrow={t('Calculator')}
        title={t('Retirement calculator')}
        description={t('Estimate your superannuation at retirement and compare up to three scenarios.')}
      />
      <SuAlert
        message={t(
          'This is a demonstration with synthetic data. Results are estimates, not financial advice, and do not predict what you will receive.',
        )}
      />
      <Suspense
        fallback={<SuLoading label={t('Loading the calculator…')} className="h-96" />}
      >
        <CalculatorSection />
      </Suspense>
    </>
  )
}
