import 'server-only'
import { API_BASE_URL, API_TIMEOUT_MS } from '@/lib/api-config'
import type { AccountSummaryData, Transaction } from './types'

export type DashboardResult =
  | { status: 'ok'; account: AccountSummaryData; transactions: Transaction[] }
  | { status: 'no-account' }
  | { status: 'unauthorized' }
  | { status: 'error' }

export async function loadDashboard(
  accessToken: string,
  locale: Locale,
): Promise<DashboardResult> {
  const get = (path: string) =>
    fetch(`${API_BASE_URL}${path}`, {
      cache: 'no-store',
      signal: AbortSignal.timeout(API_TIMEOUT_MS),
      headers: { Authorization: `Bearer ${accessToken}`, 'Accept-Language': locale },
    })

  try {
    const responses = await Promise.all([
      get('/member/account/'),
      get('/member/transactions/'),
    ])
    if (responses.some((r) => r.status === 401)) return { status: 'unauthorized' }
    if (responses.some((r) => r.status === 404)) return { status: 'no-account' }
    const failed = responses.find((r) => !r.ok)
    if (failed) throw new Error(`${failed.url} returned ${failed.status}`)
    const [account, transactions] = await Promise.all(responses.map((r) => r.json()))
    return { status: 'ok', account, transactions }
  } catch (error) {
    console.error('Loading the dashboard failed', error)
    return { status: 'error' }
  }
}
