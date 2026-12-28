import { getAccount } from '../api'
import { AccountSummary } from './AccountSummary'
import { LoadError } from './LoadError'
import { SummaryGrid } from './SummaryGrid'

export async function AccountSection() {
  const { t } = await getI18n()
  const result = await getAccount()

  if (result.ok) {
    return (
      <>
        <AccountSummary account={result.data} />
        <SummaryGrid account={result.data} />
      </>
    )
  }
  if (result.status !== 404) {
    return <LoadError message={t('Unable to load your account.')} />
  }
  return (
    <SuEmptyState
      headingLevel="h1"
      title={t('No account found')}
      description={t('There is no synthetic member account associated with this session.')}
    />
  )
}
