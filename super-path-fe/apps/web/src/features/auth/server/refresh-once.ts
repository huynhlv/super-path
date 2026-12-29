import 'server-only'
import type { SessionTokens } from '@/lib/session'
import { refreshSession } from './api'

// The API revokes a refresh token as soon as it is used. Requests sent together
// (two tabs, or a page and an action) all carry the same one, so they must share
// a single refresh. The result is kept briefly for requests already on their way.
// This is per process: with several server instances, use sticky sessions or a
// shared store.
const GRACE_MS = 10_000
const refreshes = new Map<string, Promise<SessionTokens | null>>()

export function refreshOnce(refresh: string) {
  let pending = refreshes.get(refresh)
  if (!pending) {
    pending = refreshSession(refresh)
    refreshes.set(refresh, pending)
    pending.then(
      () => setTimeout(() => refreshes.delete(refresh), GRACE_MS).unref(),
      () => refreshes.delete(refresh),
    )
  }
  return pending
}
