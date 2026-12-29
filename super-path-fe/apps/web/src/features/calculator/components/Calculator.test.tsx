// @vitest-environment jsdom
import { cleanup, render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, beforeEach, expect, test, vi } from 'vitest'
import { calculateAction } from '../actions'
import type { ScenarioResult, StartingPoint } from '../types'
import { Calculator } from './Calculator'

vi.mock('../actions', () => ({ calculateAction: vi.fn() }))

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

const amounts = {
  employer_contributions_cents: 0,
  salary_sacrifice_cents: 0,
  contributions_tax_cents: 0,
  costs_cents: 0,
  investment_earnings_cents: 0,
}
const result: ScenarioResult = {
  name: 'Current plan',
  retirement_age: 67,
  final_balance_cents: 90000000,
  final_balance_today_cents: 50000000,
  difference_today_cents: 0,
  totals: amounts,
  warnings: [],
  years: [
    {
      ...amounts,
      age: 41,
      opening_balance_cents: 12875000,
      closing_balance_cents: 90000000,
      closing_balance_today_cents: 50000000,
    },
  ],
}

const button = (name: string) => screen.getByRole('button', { name })

beforeEach(() => {
  vi.mocked(calculateAction).mockReset()
  render(<Calculator start={start} />)
})
afterEach(cleanup)

test('sends cents and moves to the results', async () => {
  vi.mocked(calculateAction).mockResolvedValue({ scenarios: [result] })

  await userEvent.type(screen.getByLabelText('Current age'), '40')
  await userEvent.type(screen.getByLabelText(/^Yearly salary before tax/), '100,000')
  await userEvent.click(button('Calculate'))

  const results = await screen.findByRole('region', { name: 'Results' })
  expect(document.activeElement).toBe(results)
  expect(vi.mocked(calculateAction).mock.calls[0][0].member).toMatchObject({
    current_age: 40,
    annual_salary_cents: 10000000,
    current_balance_cents: 12875000,
  })
})

test('results are marked as outdated after an edit', async () => {
  vi.mocked(calculateAction).mockResolvedValue({ scenarios: [result] })
  await userEvent.click(button('Calculate'))
  await screen.findByRole('region', { name: 'Results' })
  expect(screen.queryByRole('alert')).toBeNull()

  await userEvent.type(screen.getByLabelText('Current age'), '41')

  expect(screen.getByRole('alert').textContent).toContain('Calculate again')
})

test('focuses the first invalid value, and forgets its error once edited', async () => {
  vi.mocked(calculateAction).mockResolvedValue({
    error: 'Check the highlighted values and try again.',
    fieldErrors: { 'member.current_age': 'Enter your age.' },
  })
  await userEvent.click(button('Calculate'))

  const age = screen.getByLabelText('Current age')
  await waitFor(() => expect(document.activeElement).toBe(age))
  expect(screen.getByText('Enter your age.')).toBeTruthy()

  await userEvent.type(age, '4')

  expect(screen.queryByText('Enter your age.')).toBeNull()
})

test('compares one to three scenarios', async () => {
  await userEvent.click(button('Add scenario'))
  expect(screen.getAllByLabelText('Scenario name')).toHaveLength(3)
  expect(screen.queryByRole('button', { name: 'Add scenario' })).toBeNull()

  await userEvent.click(button('Remove scenario 3'))
  await userEvent.click(button('Remove scenario 2'))

  expect(screen.getAllByLabelText('Scenario name')).toHaveLength(1)
  expect(screen.queryByRole('button', { name: /^Remove scenario/ })).toBeNull()
})
