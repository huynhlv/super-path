import Link from 'next/link'
import { SuAlert, SuDataTable, SuPageHeader } from '@superpath/ui'
import { TransactionTable } from '@/features/transactions/components/TransactionTable'
import type { Transaction } from '@/features/transactions/types'
import { getI18n } from '@/lib/i18n-server'
import { STATEMENT_FIELDS } from '../constants'
import type { ImportDetail } from '../types'

export async function ConfirmedValues({ item }: { item: ImportDetail }) {
  const { t, formatDate, formatMoney } = await getI18n()
  const { reviewed, extracted } = item
  if (!reviewed || !extracted) return null

  const show = ({ name, kind }: (typeof STATEMENT_FIELDS)[number]) => {
    const value = reviewed[name]
    if (value === null) return '–'
    if (kind === 'money') return formatMoney(value as number)
    return kind === 'date' ? formatDate(value as string) : value
  }

  return (
    <>
      <SuAlert
        tone="success"
        message={t('This statement has been added to your account.')}
        action={
          <Link href="/" className="font-medium underline underline-offset-4">
            {t('View your account')}
          </Link>
        }
      />
      <SuDataTable
        caption={t('Statement details')}
        columns={[
          { id: 'label', header: t('Detail'), render: (field) => t(field.label) },
          {
            id: 'printed',
            header: t('On the statement'),
            align: 'right',
            cellClassName: 'text-muted-foreground',
            render: (field) => extracted.fields[field.name].raw ?? t('Not found'),
          },
          {
            id: 'confirmed',
            header: t('Confirmed'),
            align: 'right',
            cellClassName: 'font-medium tabular-nums',
            render: show,
          },
        ]}
        data={STATEMENT_FIELDS}
        getRowKey={(field) => field.name}
        emptyTitle=""
      />
      <section className="space-y-4">
        <SuPageHeader as="h2" title={t('Transactions')} />
        <TransactionTable
          // Every value is present once an import is confirmed.
          transactions={reviewed.transactions.map(
            (row, index) => ({ ...row, uuid: String(index) }) as Transaction,
          )}
        />
      </section>
    </>
  )
}
