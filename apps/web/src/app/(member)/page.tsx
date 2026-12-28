import { redirect } from 'next/navigation'
import { getAccessToken } from '@/features/auth/server/access'
import { loadDashboard } from '@/features/dashboard/api'
import { AccountSummary } from '@/features/dashboard/components/AccountSummary'
import { LoadError } from '@/features/dashboard/components/LoadError'
import { SummaryGrid } from '@/features/dashboard/components/SummaryGrid'
import { Transactions } from '@/features/dashboard/components/Transactions'

export default async function DashboardPage() {
  const { t, locale } = await getI18n()
  const accessToken = await getAccessToken()
  if (!accessToken) return <LoadError message={t('Unable to load your account.')} />

  const result = await loadDashboard(accessToken, locale)
  if (result.status === 'unauthorized') redirect('/login?expired')
  if (result.status === 'error') {
    return <LoadError message={t('Unable to load your account.')} />
  }
  if (result.status === 'no-account') {
    return (
      <SuEmptyState
        headingLevel="h1"
        title={t('No account found')}
        description={t(
          'There is no synthetic member account associated with this session.',
        )}
      />
    )
  }

  return (
    <>
      <AccountSummary account={result.account} />
      <SummaryGrid account={result.account} />
      <Transactions transactions={result.transactions} />
    </>
  )
}
