import { SuStatCard } from '@superpath/ui'
import { TRANSACTION_CATEGORIES } from '@/features/transactions/constants'
import { getI18n } from '@/lib/i18n-server'
import type { AccountSummaryData } from '../types'

export interface SummaryGridProps {
  account: AccountSummaryData
}

export async function SummaryGrid({ account }: SummaryGridProps) {
  const { t, formatMoney } = await getI18n()

  return (
    <section
      aria-label={t('Account activity summary')}
      className="grid grid-cols-1 gap-4 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-5"
    >
      {TRANSACTION_CATEGORIES.map((category) => (
        <SuStatCard
          key={category.value}
          label={t(category.pluralLabel)}
          value={formatMoney(account.totals[category.totalKey])}
          tone={category.negative ? 'negative' : 'default'}
        />
      ))}
    </section>
  )
}
