import { describe, expect, it } from 'vitest'
import { ageTicks, axisTicks, toSeries } from './chart'
import { createDraft, toInputs } from './draft'
import type { ScenarioResult, StartingPoint } from './types'

const start: StartingPoint = {
  current_balance_cents: 12875000,
  balance_date: '2025-06-30',
  annual_costs_cents: 122003,
  rules: {
    financial_year: '2026-27',
    super_guarantee_percent: '12.00',
    contributions_tax_percent: '15.00',
    concessional_cap_cents: 3250000,
    preservation_age: 60,
  },
}
const draft = createDraft(start, { current: 'A', extra: 'B' })

describe('inputs', () => {
  it('start from the account and leave unknown values empty', () => {
    const { member, scenarios } = toInputs(draft)
    expect(member).toMatchObject({
      current_age: null,
      annual_salary_cents: null,
      current_balance_cents: 12875000,
      annual_costs_cents: 122003,
    })
    expect(scenarios.map((s) => [s.name, s.salary_sacrifice_cents])).toEqual([
      ['A', 0],
      ['B', 500000],
    ])
    expect(scenarios[0]).not.toHaveProperty('id')
  })

  it('never guess at text they cannot read', () => {
    const member = (changes: Partial<typeof draft.member>) =>
      toInputs({ ...draft, member: { ...draft.member, ...changes } }).member
    expect(member({ current_age: ' 40 ' }).current_age).toBe(40)
    expect(member({ current_age: '40.5' }).current_age).toBeNull()
    expect(member({ annual_salary_cents: '$95,000' }).annual_salary_cents).toBe(9500000)
    expect(member({ annual_salary_cents: '12.000' }).annual_salary_cents).toBeNull()
    expect(member({ inflation_percent: '2.5 %' }).inflation_percent).toBe('2.5')
  })
})

describe('chart', () => {
  it('starts at the current balance', () => {
    const years = [
      { age: 41, opening_balance_cents: 100, closing_balance_today_cents: 110 },
      { age: 42, opening_balance_cents: 115, closing_balance_today_cents: 120 },
    ]
    expect([...toSeries({ years } as ScenarioResult)]).toEqual([
      [40, 100],
      [41, 110],
      [42, 120],
    ])
  })

  it('has round ticks that cover the data', () => {
    expect(axisTicks(93)).toEqual([0, 25, 50, 75, 100])
    expect(axisTicks(0)).toEqual([0, 1])
    expect(ageTicks(40, 67)).toEqual([40, 45, 50, 55, 60, 65])
    expect(ageTicks(66, 67)).toEqual([66, 67])
  })
})
