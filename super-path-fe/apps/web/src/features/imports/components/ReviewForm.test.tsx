// @vitest-environment jsdom
import { cleanup, render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, beforeEach, expect, test, vi } from 'vitest'
import { confirmAction, saveReviewAction } from '../actions'
import { STATEMENT_FIELDS } from '../constants'
import type { ImportIssue, ReviewableImport } from '../types'
import { ReviewForm } from './ReviewForm'

vi.mock('../actions', () => ({ confirmAction: vi.fn(), saveReviewAction: vi.fn() }))

const WARNING: ImportIssue = {
  key: 'fund_name:changed',
  code: 'changed',
  severity: 'warning',
  field: 'fund_name',
  message: 'This is not the fund on your account.',
}
const ERROR: ImportIssue = {
  key: 'fees_cents:missing',
  code: 'missing',
  severity: 'error',
  field: 'fees_cents',
  message: 'Enter this value.',
}

const importWith = (changes: Partial<ReviewableImport> = {}): ReviewableImport => ({
  uuid: '6edf0783-5063-4c47-8486-ddb11c2b68bf',
  status: 'review_required',
  original_filename: 'synthetic.pdf',
  created_at: '2026-01-05T00:00:00Z',
  failure: null,
  revision: 1,
  extracted: {
    fields: Object.fromEntries(
      STATEMENT_FIELDS.map(({ name }) => [
        name,
        { raw: 'as printed', confidence: 'high', warnings: [], candidates: [] },
      ]),
    ),
    transactions: [],
    unread_rows: [],
  },
  normalised: null,
  reviewed: {
    fund_name: 'Synthetic Super Fund',
    period_start: '2025-07-01',
    period_end: '2025-12-31',
    opening_balance_cents: 12875000,
    closing_balance_cents: 13000000,
    employer_contributions_cents: 0,
    employee_contributions_cents: 0,
    investment_earnings_cents: 0,
    fees_cents: -18500,
    insurance_cents: -21000,
    transactions: [],
  },
  issues: [],
  events: [],
  ...changes,
})

const button = (name: string) => screen.getByRole<HTMLButtonElement>('button', { name })

beforeEach(() => {
  vi.mocked(confirmAction).mockReset()
  vi.mocked(saveReviewAction).mockReset()
})
afterEach(cleanup)

test('a statement without issues can be confirmed at once', async () => {
  const item = importWith()
  vi.mocked(confirmAction).mockResolvedValue({ item })
  render(<ReviewForm item={item} />)

  await userEvent.click(button('Confirm import'))

  expect(confirmAction).toHaveBeenCalledWith(item.uuid, 1, [])
})

test('every warning must be ticked before confirming', async () => {
  const item = importWith({ issues: [WARNING] })
  vi.mocked(confirmAction).mockResolvedValue({ item })
  render(<ReviewForm item={item} />)
  expect(button('Confirm import').disabled).toBe(true)

  await userEvent.click(screen.getByRole('checkbox'))
  await userEvent.click(button('Confirm import'))

  expect(confirmAction).toHaveBeenCalledWith(item.uuid, 1, [WARNING.key])
})

test('an error blocks confirming until a correction is saved', async () => {
  const item = importWith({ issues: [ERROR] })
  const reviewed = { ...item.reviewed, fees_cents: -20000 }
  vi.mocked(saveReviewAction).mockResolvedValue({
    item: importWith({ revision: 2, reviewed }),
  })
  render(<ReviewForm item={item} />)
  const fees = screen.getByLabelText('Fees')
  expect(fees.getAttribute('aria-invalid')).toBe('true')
  expect(button('Confirm import').disabled).toBe(true)

  await userEvent.clear(fees)
  await userEvent.type(fees, '-200')
  await userEvent.click(button('Save corrections'))

  expect(saveReviewAction).toHaveBeenCalledWith(item.uuid, 1, reviewed)
  await waitFor(() => expect(button('Confirm import').disabled).toBe(false))
})

test('unsaved edits and unreadable amounts cannot be confirmed', async () => {
  render(<ReviewForm item={importWith()} />)
  const fees = screen.getByLabelText('Fees')

  await userEvent.clear(fees)
  await userEvent.type(fees, 'lots')

  expect(screen.getByText('Enter an amount such as 1234.50 or -1234.50.')).toBeTruthy()
  expect(button('Save corrections').disabled).toBe(true)
  expect(button('Confirm import').disabled).toBe(true)
})

test('a refused save keeps what the member typed', async () => {
  vi.mocked(saveReviewAction).mockResolvedValue({ error: 'This import has changed.' })
  render(<ReviewForm item={importWith()} />)
  const fund = screen.getByLabelText<HTMLInputElement>('Fund name')

  await userEvent.type(fund, ' Two')
  await userEvent.click(button('Save corrections'))

  expect((await screen.findByRole('alert')).textContent).toBe('This import has changed.')
  expect(fund.value).toBe('Synthetic Super Fund Two')
})
