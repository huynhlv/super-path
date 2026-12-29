import { LoadError } from '@/components/LoadError'
import type { TransactionCategory } from '@/features/transactions/types'
import { getI18n } from '@/lib/i18n-server'
import { getTransactions } from '../server/api'
import { AccountTransactionTable } from './AccountTransactionTable'
import { TransactionFilter } from './TransactionFilter'

export async function TransactionSection({ category }: { category?: TransactionCategory }) {
  const { t } = await getI18n()
  const result = await getTransactions(category)

  if (!result.ok) {
    // No account: the account section already says so.
    if (result.status === 404) return null
    return <LoadError message={t('Unable to load your transactions.')} />
  }
  return (
    <section className="space-y-4">
      <TransactionFilter category={category} />
      {/* The key makes another filter start at the top. */}
      <AccountTransactionTable
        key={category}
        category={category}
        firstPage={result.data}
      />
    </section>
  )
}
