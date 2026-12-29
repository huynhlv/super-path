// @vitest-environment jsdom
import { cleanup, render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, beforeEach, expect, test, vi } from 'vitest'
import { registerAction } from '../actions'
import { RegisterForm } from './RegisterForm'

vi.mock('../actions', () => ({ registerAction: vi.fn() }))

async function submit() {
  await userEvent.type(screen.getByLabelText('Username'), 'new-member')
  await userEvent.type(screen.getByLabelText('Password'), 'a long passphrase')
  await userEvent.type(screen.getByLabelText('Confirm password'), 'a long passphrase')
  await userEvent.click(screen.getByRole('button', { name: 'Create account' }))
}

beforeEach(() => {
  vi.mocked(registerAction).mockReset()
  render(<RegisterForm />)
})
afterEach(cleanup)

test('a refused value is explained at its input, which gets the focus', async () => {
  vi.mocked(registerAction).mockResolvedValue({
    username: 'new-member',
    fieldErrors: { username: 'This username is already taken.' },
  })

  await submit()

  await screen.findByText('This username is already taken.')
  const username = screen.getByLabelText<HTMLInputElement>('Username')
  expect(username.getAttribute('aria-invalid')).toBe('true')
  expect(document.activeElement).toBe(username)
  expect(username.value).toBe('new-member')
})

test('a failure is shown above the form', async () => {
  vi.mocked(registerAction).mockResolvedValue({ username: 'new-member', error: 'Try again.' })

  await submit()

  expect((await screen.findByRole('alert')).textContent).toContain('Try again.')
})
