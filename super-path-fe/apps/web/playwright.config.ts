import { defineConfig, devices } from '@playwright/test'

/** Tests the running demo with its data just reset. See End-to-End Test in the README. */
export default defineConfig({
  testDir: './e2e',
  outputDir: './test-results',
  // The tests share one demo member.
  workers: 1,
  forbidOnly: !!process.env.CI,
  reporter: process.env.CI ? [['github'], ['list']] : 'list',
  use: {
    ...devices['Desktop Chrome'],
    baseURL: process.env.E2E_BASE_URL ?? 'http://localhost:3000',
    locale: 'en-AU',
    trace: 'retain-on-failure',
  },
})
