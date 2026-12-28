import { cookies } from 'next/headers'
import { redirect } from 'next/navigation'
import { AppHeader } from '@/features/auth/components/AppHeader'
import { loadDashboard } from '@/features/dashboard/api'
import { AccountSummary } from '@/features/dashboard/components/AccountSummary'
import { LoadError } from '@/features/dashboard/components/LoadError'
import { SummaryGrid } from '@/features/dashboard/components/SummaryGrid'
import { Transactions } from '@/features/dashboard/components/Transactions'
import { ACCESS_COOKIE, REFRESH_COOKIE } from '@/features/auth/server/session'

async function Dashboard() {
  const { t, locale } = await getI18n()
  const store = await cookies()
  const accessToken = store.get(ACCESS_COOKIE)?.value

  if (!accessToken) {
    // A refresh cookie on its own means the proxy could not reach the API.
    if (store.has(REFRESH_COOKIE)) return <LoadError />
    redirect('/login')
  }

  const result = await loadDashboard(accessToken, locale)
  if (result.status === 'unauthorized') redirect('/login?expired')
  if (result.status === 'error') return <LoadError />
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

export default function DashboardPage() {
  return (
    <div className="mx-auto max-w-6xl space-y-8 px-4 pb-16 sm:px-6 lg:px-8">
      <AppHeader />
      <main className="space-y-8">
        <Dashboard />
      </main>
    </div>
  )
}
