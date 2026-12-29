import { fileURLToPath } from 'node:url'
import { expect, test } from '@playwright/test'
import type { Page } from '@playwright/test'

const PDF = fileURLToPath(
  new URL('../../../../super-path-be/samples/synthetic-statement-2025-h2.pdf', import.meta.url),
)

async function signIn(page: Page, username: string) {
  await page.goto('/')
  await page.getByLabel('Username').fill(username)
  await page.getByLabel('Password').fill('Synthetic-Password-123')
  await page.getByRole('button', { name: 'Sign in' }).click()
  await expect(page.getByRole('button', { name: 'Sign out' })).toBeVisible()
}

test('a member imports a statement, and an administrator sees only its progress', async ({
  page,
  browser,
}) => {
  await signIn(page, 'sarah-synthetic')
  await page.getByRole('link', { name: 'Statements' }).click()

  await page.getByLabel('Statement PDF').setInputFiles(PDF)
  await page.getByRole('button', { name: 'Upload statement' }).click()

  // The worker reads the PDF, and the page follows by itself.
  await expect(page.getByLabel('Fund name')).toHaveValue('Synthetic Super Fund', {
    timeout: 30_000,
  })
  const closing = await page.getByLabel('Closing balance').inputValue()

  // A correction must be saved before confirming.
  const description = page.getByLabel('Description').first()
  await description.fill('Checked by the member')
  await expect(page.getByRole('button', { name: 'Confirm import' })).toBeDisabled()
  await page.getByRole('button', { name: 'Save corrections' }).click()
  await expect(page.getByText('Your corrections are saved.')).toBeVisible()
  await page.getByRole('button', { name: 'Confirm import' }).click()
  await expect(page.getByText('This statement has been added to your account.')).toBeVisible()

  await page.getByRole('link', { name: 'View your account' }).click()
  const balance = Number(closing).toLocaleString('en-AU', { style: 'currency', currency: 'AUD' })
  await expect(page.getByText(balance).first()).toBeVisible()
  await expect(page.getByRole('cell', { name: 'Checked by the member' })).toBeVisible()

  const admin = await (await browser.newContext()).newPage()
  await signIn(admin, 'admin-synthetic')
  await expect(admin).toHaveURL('/admin')
  const row = admin.getByRole('row').filter({ hasText: 'Confirmed' }).first()
  await row.getByRole('link').click()
  await expect(admin.getByRole('cell', { name: 'Corrections saved' })).toBeVisible()
  await expect(admin.locator('main')).not.toContainText(balance)
  await expect(admin.locator('main')).not.toContainText('synthetic-statement-2025-h2.pdf')
})

test('signing out ends access to member pages', async ({ page }) => {
  await signIn(page, 'sarah-synthetic')
  await page.getByRole('button', { name: 'Sign out' }).click()
  await expect(page).toHaveURL('/login')
  await page.goto('/imports')
  await expect(page).toHaveURL('/login')
})
