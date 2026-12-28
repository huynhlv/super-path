import type { TransactionCategory } from '@/features/dashboard/types'
import type { CentsAmount } from '@/types'
import { STATEMENT_FIELDS } from './constants'
import type { MoneyField, StatementField, StatementValues } from './types'

export interface DraftTransaction {
  /** Identifies the row while editing. Not sent to the API. */
  id: number
  date: string
  category: TransactionCategory | ''
  description: string
  amount: string
}

/** The review form's contents: every value is the text in its input. */
export interface ReviewDraft {
  fields: Record<StatementField, string>
  transactions: DraftTransaction[]
}

export function centsToText(cents: CentsAmount | null): string {
  if (cents === null) return ''
  const digits = String(Math.abs(cents)).padStart(3, '0')
  return `${cents < 0 ? '-' : ''}${digits.slice(0, -2)}.${digits.slice(-2)}`
}

/** Integer cents without floating-point arithmetic. Undefined when not an amount. */
export function textToCents(text: string): CentsAmount | null | undefined {
  const value = text.trim()
  if (!value) return null
  const match = value.match(/^(-?)\$?(-?)(\d{1,3}(?:,\d{3})+|\d{1,12})(?:\.(\d{1,2}))?$/)
  if (!match || (match[1] && match[2])) return undefined
  const cents = Number(match[3].replaceAll(',', '') + (match[4] ?? '').padEnd(2, '0'))
  if (!Number.isSafeInteger(cents)) return undefined
  return cents && (match[1] || match[2]) ? -cents : cents
}

export function toDraft(values: StatementValues): ReviewDraft {
  const fields = {} as ReviewDraft['fields']
  for (const { name, kind } of STATEMENT_FIELDS) {
    fields[name] =
      kind === 'money'
        ? centsToText(values[name as MoneyField])
        : ((values[name] as string | null) ?? '')
  }
  return {
    fields,
    transactions: values.transactions.map((row, id) => ({
      id,
      date: row.date ?? '',
      category: row.category ?? '',
      description: row.description,
      amount: centsToText(row.amount_cents),
    })),
  }
}

/** `invalid` lists the paths of amounts that could not be understood. */
export function fromDraft(draft: ReviewDraft): {
  values: StatementValues
  invalid: string[]
} {
  const invalid: string[] = []
  const cents = (path: string, text: string) => {
    const value = textToCents(text)
    if (value === undefined) invalid.push(path)
    return value ?? null
  }

  const values: Record<string, unknown> = {}
  for (const { name, kind } of STATEMENT_FIELDS) {
    const text = draft.fields[name]
    values[name] = kind === 'money' ? cents(name, text) : text.trim() || null
  }
  values.transactions = draft.transactions.map((row, index) => ({
    date: row.date || null,
    category: row.category || null,
    description: row.description.trim(),
    amount_cents: cents(`transactions.${index}.amount_cents`, row.amount),
  }))
  return { values: values as unknown as StatementValues, invalid }
}
