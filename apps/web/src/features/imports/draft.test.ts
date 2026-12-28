import { describe, expect, it } from 'vitest'
import { centsToText, fromDraft, textToCents, toDraft } from './draft'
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

describe('amounts', () => {
  it('reads what members are likely to type', () => {
    const cases: [string, number | null | undefined][] = [
      ['1234.56', 123456],
      ['$1,234.5', 123450],
      ['-$185', -18500],
      ['$-185.00', -18500],
      ['1.15', 115],
      ['-0', 0],
      ['  ', null],
      ['1.234,50', undefined],
      ['1,23', undefined],
      ['--5', undefined],
      ['-$-5', undefined],
      ['12abc', undefined],
      ['1.005', undefined],
    ]
    for (const [text, cents] of cases) expect(textToCents(text), text).toBe(cents)
  })

  it('writes cents exactly', () => {
    expect([0, 5, -29, 12875000].map(centsToText)).toEqual([
      '0.00', '0.05', '-0.29', '128750.00',
    ])
  })
})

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
