import type { TransactionCategory } from '@/features/transactions/types'
import { centsToText, textToCents } from '@/lib/money'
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
