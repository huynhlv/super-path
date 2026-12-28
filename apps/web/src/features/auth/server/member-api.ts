import 'server-only'
import { redirect } from 'next/navigation'
import { apiFetch } from '@/lib/api-client'
import type { ApiRequest } from '@/lib/api-client'
import { getI18n } from '@/lib/i18n-server'
import { getAccessToken } from './access'

/**
 * `status` is 0 when the API could not be reached. `detail` is the API's own
 * message, in the member's language. `fieldErrors` holds its messages about single
 * values, by path, such as `scenarios.1.name`.
 */
export type ApiResult<T> =
  | { ok: true; data: T }
  | {
      ok: false
      status: number
      detail?: string
      fieldErrors?: Record<string, string>
    }

/**
 * Call the API as the signed-in member. The token is read here and never leaves,
 * so pages and components cannot pass it on by mistake. An ended session goes to
 * the login page; every other failure is a result for the caller to show.
 *
 * Wrap reads in React's `cache` so components can share them. React does not
 * do that by itself, because each request carries a timeout signal.
 */
export async function memberApi<T>(
  path: string,
  request: Omit<ApiRequest, 'locale' | 'headers'> = {},
): Promise<ApiResult<T>> {
  const accessToken = await getAccessToken()
  if (!accessToken) return { ok: false, status: 0 }
  const { locale } = await getI18n()
  const result = await send<T>(path, {
    ...request,
    locale,
    headers: { Authorization: `Bearer ${accessToken}` },
  })
  // Outside `send`, whose catch block would swallow the redirect.
  if (!result.ok && result.status === 401) redirect('/login?expired')
  return result
}

async function send<T>(path: string, request: ApiRequest): Promise<ApiResult<T>> {
  try {
    const response = await apiFetch(path, request)
    if (response.ok) return { ok: true, data: (await response.json()) as T }
    if (response.status >= 500) {
      console.error(`${request.method ?? 'GET'} ${path} returned ${response.status}`)
      return { ok: false, status: response.status }
    }
    const body = (await response.json().catch(() => null)) as { detail?: unknown } | null
    const detail = typeof body?.detail === 'string' ? body.detail : undefined
    if (response.status !== 400 || detail) {
      return { ok: false, status: response.status, detail }
    }
    return { ok: false, status: 400, fieldErrors: flattenErrors(body) }
  } catch (error) {
    console.error(`${request.method ?? 'GET'} ${path} failed`, error)
    return { ok: false, status: 0 }
  }
}

/** Turns the API's nested validation errors into one message per path. */
function flattenErrors(
  errors: unknown,
  path = '',
  found: Record<string, string> = {},
): Record<string, string> {
  if (Array.isArray(errors) && typeof errors[0] === 'string') {
    found[path] = errors[0]
  } else if (errors && typeof errors === 'object') {
    for (const [key, value] of Object.entries(errors)) {
      flattenErrors(value, path ? `${path}.${key}` : key, found)
    }
  }
  return found
}
