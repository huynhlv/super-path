'use client'

import { useOptimistic, useTransition } from 'react'
import { useRouter } from 'next/navigation'
import {
  Label,
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
  SuPageHeader,
} from '@superpath/ui'
import { TRANSACTION_CATEGORIES } from '@/features/transactions/constants'
import type { TransactionCategory } from '@/features/transactions/types'
import { useI18n } from '@/lib/i18n-client'
import { withQuery } from '@/lib/paging'

const ALL_VALUE = 'all'

/** The API filters, because the browser does not have every transaction. */
export function TransactionFilter({ category }: { category?: TransactionCategory }) {
  const { t } = useI18n()
  const router = useRouter()
  const [, startTransition] = useTransition()
  // Shows the choice at once, while the transactions load.
  const [selected, setSelected] = useOptimistic<string>(category ?? ALL_VALUE)

  function choose(value: string) {
    startTransition(() => {
      setSelected(value)
      router.push(withQuery('/', { category: value === ALL_VALUE ? undefined : value }), {
        scroll: false,
      })
    })
  }

  const options = [
    { value: ALL_VALUE, label: t('All transactions') },
    ...TRANSACTION_CATEGORIES.map((item) => ({
      value: item.value,
      label: t(item.pluralLabel),
    })),
  ]

  return (
    <SuPageHeader
      as="h2"
      eyebrow={t('Activity')}
      title={t('Transactions')}
      actions={
        <div className="flex items-center gap-2">
          <Label htmlFor="category-filter" className="text-muted-foreground">
            {t('Filter')}
          </Label>
          <Select
            value={selected}
            items={options}
            onValueChange={(value) => choose(value ?? ALL_VALUE)}
          >
            <SelectTrigger
              id="category-filter"
              aria-label={t('Filter')}
              className="min-w-48"
            >
              <SelectValue />
            </SelectTrigger>
            <SelectContent align="end">
              {options.map((option) => (
                <SelectItem key={option.value} value={option.value}>
                  {option.label}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>
        </div>
      }
    />
  )
}
