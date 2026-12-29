import 'server-only'
import { redirect } from 'next/navigation'
import { FetchError } from 'ofetch'
import { flattenErrors } from '@/lib/api-errors'
import { $fetch } from '@/lib/fetch'
import { getI18n } from '@/lib/i18n-server'
import { getAccessToken } from './access'

export interface ApiRequest {
  method?: 'GET' | 'POST' | 'PUT' | 'PATCH' | 'DELETE'
  json?: object
  form?: FormData
}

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
  request: ApiRequest = {},
): Promise<ApiResult<T>> {
  const accessToken = await getAccessToken()
  if (!accessToken) return { ok: false, status: 0 }
  const { locale } = await getI18n()
  const result = await send<T>(path, request, {
    Authorization: `Bearer ${accessToken}`,
    'Accept-Language': locale,
  })
  // Outside `send`, whose catch block would swallow the redirect.
  if (!result.ok && result.status === 401) redirect('/login?expired')
  return result
}

async function send<T>(
  path: string,
  { method = 'GET', json, form }: ApiRequest,
  headers: Record<string, string>,
): Promise<ApiResult<T>> {
  try {
    const data = await $fetch<T>(path, { method, body: form ?? json, headers })
    return { ok: true, data }
  } catch (error) {
    // Never log a `FetchError` itself: it holds the request and its token.
    const { status = 0, data, cause } =
      error instanceof FetchError ? error : { cause: error }
    if (status === 0 || status >= 500) {
      console.error(`${method} ${path} failed`, status || cause)
      return { ok: false, status }
    }
    if (typeof data?.detail === 'string') return { ok: false, status, detail: data.detail }
    if (status === 400) return { ok: false, status, fieldErrors: flattenErrors(data) }
    return { ok: false, status }
  }
}
