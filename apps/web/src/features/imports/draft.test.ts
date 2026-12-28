import { describe, expect, it } from 'vitest'
import { fromDraft, toDraft } from './draft'
import type { StatementValues } from './types'

const values: StatementValues = {
  fund_name: 'Synthetic Super Fund',
  period_start: '2025-07-01',
  period_end: '2025-12-31',
  opening_balance_cents: 12875000,
  closing_balance_cents: null,
  employer_contributions_cents: 0,
  employee_contributions_cents: 5,
  investment_earnings_cents: -41020,
  fees_cents: -18500,
  insurance_cents: -21000,
  transactions: [
    { date: '2025-07-31', category: 'fee', description: 'Fee', amount_cents: -29 },
    { date: null, category: null, description: '', amount_cents: null },
  ],
}

describe('draft', () => {
  it('returns the same values when nothing was edited', () => {
    expect(fromDraft(toDraft(values))).toEqual({ values, invalid: [] })
  })

  it('names the amounts it cannot read', () => {
    const draft = toDraft(values)
    draft.fields.fees_cents = 'lots'
    draft.transactions[1].amount = '1.2.3'
    expect(fromDraft(draft).invalid).toEqual([
      'fees_cents',
      'transactions.1.amount_cents',
    ])
  })
})
