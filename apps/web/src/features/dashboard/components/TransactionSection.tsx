import { getTransactions } from '../api'
import { LoadError } from './LoadError'
import { Transactions } from './Transactions'

export async function TransactionSection() {
  const { t } = await getI18n()
  const result = await getTransactions()

  if (result.ok) return <Transactions transactions={result.data} />
  // No account: the account section already says so.
  if (result.status === 404) return null
  return <LoadError message={t('Unable to load your transactions.')} />
}
