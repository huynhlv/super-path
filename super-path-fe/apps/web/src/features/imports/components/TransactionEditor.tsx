'use client'

import {
  Button,
  Input,
  Label,
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@superpath/ui'
import { TRANSACTION_CATEGORIES } from '@/features/transactions/constants'
import { useI18n } from '@/lib/i18n-client'
import type { DraftTransaction } from '../draft'
import type { ImportIssue } from '../types'
import { describedBy, FieldNotes } from './FieldNotes'

const COLUMNS = 'lg:grid-cols-[9.5rem_13rem_minmax(0,1fr)_9rem_5rem]'

export interface TransactionEditorProps {
  rows: DraftTransaction[]
  issuesAt: (path: string) => ImportIssue[]
  onChange: (rows: DraftTransaction[]) => void
}

export function TransactionEditor({ rows, issuesAt, onChange }: TransactionEditorProps) {
  const { t } = useI18n()
  const options = TRANSACTION_CATEGORIES.map((item) => ({
    value: item.value,
    label: t(item.label),
  }))
  const update = (id: number, change: Partial<DraftTransaction>) =>
    onChange(rows.map((row) => (row.id === id ? { ...row, ...change } : row)))
  const add = () =>
    onChange([
      ...rows,
      {
        id: Math.max(-1, ...rows.map((row) => row.id)) + 1,
        date: '',
        category: '',
        description: '',
        amount: '',
      },
    ])

  return (
    <div className="space-y-4">
      <div
        aria-hidden="true"
        className={`hidden gap-3 text-xs font-medium text-muted-foreground lg:grid ${COLUMNS}`}
      >
        <span>{t('Date')}</span>
        <span>{t('Category')}</span>
        <span>{t('Description')}</span>
        <span>{t('Amount')}</span>
      </div>
      <ol className="space-y-4 lg:space-y-2">
        {rows.map((row, index) => {
          const path = `transactions.${index}`
          const at = (name: string) => {
            const field = `${path}.${name}`
            return { id: field, ...describedBy(field, issuesAt(field)) }
          }
          const label = (name: string, text: string) => (
            <Label htmlFor={`${path}.${name}`} className="text-xs lg:sr-only">
              {text}
            </Label>
          )
          const notes = (name: string) => (
            <FieldNotes path={`${path}.${name}`} issues={issuesAt(`${path}.${name}`)} />
          )
          return (
            <li key={row.id}>
              <fieldset
                className={`grid gap-3 rounded-lg border border-border p-3 sm:grid-cols-2 lg:border-0 lg:p-0 ${COLUMNS}`}
              >
                <legend className="text-sm font-medium lg:sr-only">
                  {t('Transaction {{number}}', { number: String(index + 1) })}
                </legend>
                <div className="space-y-1">
                  {label('date', t('Date'))}
                  <Input
                    {...at('date')}
                    type="date"
                    value={row.date}
                    onChange={(event) => update(row.id, { date: event.target.value })}
                  />
                  {notes('date')}
                </div>
                <div className="space-y-1">
                  {label('category', t('Category'))}
                  <Select
                    value={row.category || null}
                    items={options}
                    onValueChange={(value) =>
                      update(row.id, {
                        category: (value ?? '') as DraftTransaction['category'],
                      })
                    }
                  >
                    <SelectTrigger {...at('category')} className="h-9! w-full">
                      <SelectValue placeholder={t('Choose a category')} />
                    </SelectTrigger>
                    <SelectContent>
                      {options.map((option) => (
                        <SelectItem key={option.value} value={option.value}>
                          {option.label}
                        </SelectItem>
                      ))}
                    </SelectContent>
                  </Select>
                  {notes('category')}
                </div>
                <div className="space-y-1">
                  {label('description', t('Description'))}
                  <Input
                    {...at('description')}
                    maxLength={200}
                    value={row.description}
                    onChange={(event) =>
                      update(row.id, { description: event.target.value })
                    }
                  />
                  {notes('description')}
                </div>
                <div className="space-y-1">
                  {label('amount_cents', t('Amount'))}
                  <Input
                    {...at('amount_cents')}
                    inputMode="text"
                    autoComplete="off"
                    className="tabular-nums lg:text-right"
                    value={row.amount}
                    onChange={(event) => update(row.id, { amount: event.target.value })}
                  />
                  {notes('amount_cents')}
                </div>
                <Button
                  variant="ghost"
                  size="lg"
                  className="justify-self-start"
                  aria-label={t('Remove transaction {{number}}', {
                    number: String(index + 1),
                  })}
                  onClick={() => onChange(rows.filter((other) => other.id !== row.id))}
                >
                  {t('Remove')}
                </Button>
              </fieldset>
              <FieldNotes path={path} issues={issuesAt(path)} />
            </li>
          )
        })}
      </ol>
      <Button variant="outline" size="lg" onClick={add}>
        {t('Add transaction')}
      </Button>
    </div>
  )
}
