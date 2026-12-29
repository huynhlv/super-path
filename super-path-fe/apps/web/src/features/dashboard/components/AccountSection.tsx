import { redirect } from 'next/navigation'
import { SuEmptyState } from '@superpath/ui'
import { LoadError } from '@/components/LoadError'
import { getMe } from '@/features/auth/server/me'
import { getI18n } from '@/lib/i18n-server'
import { getAccount } from '../server/api'
import { AccountSummary } from './AccountSummary'
import { SummaryGrid } from './SummaryGrid'

export async function AccountSection() {
  const { t } = await getI18n()
  const result = await getAccount()

  if (result.ok) {
    return (
      <>
        <AccountSummary account={result.data} />
        {result.data.statement_period && <SummaryGrid account={result.data} />}
      </>
    )
  }
  if (result.status !== 404) {
    return <LoadError message={t('Unable to load your account.')} />
  }
  // Administrators sign in here too, but have no account of their own.
  const me = await getMe()
  if (me.ok && me.data.can_monitor_imports) redirect('/admin')
  return (
    <SuEmptyState
      headingLevel="h1"
      title={t('No account found')}
      description={t('There is no synthetic member account associated with this session.')}
    />
  )
}
