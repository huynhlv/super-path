'use client'

import { TRANSACTION_CATEGORIES } from '../constants'
import type { TransactionCategory } from '../types'

const ALL_VALUE = 'all'

export interface TransactionFilterProps {
  category: TransactionCategory | ''
  onCategoryChange: (category: TransactionCategory | '') => void
}

export function TransactionFilter({
  category,
  onCategoryChange,
}: TransactionFilterProps) {
  const { t } = useI18n()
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
            value={category || ALL_VALUE}
            items={options}
            onValueChange={(value) => {
              onCategoryChange(
                !value || value === ALL_VALUE
                  ? ''
                  : (value as TransactionCategory),
              )
            }}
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
