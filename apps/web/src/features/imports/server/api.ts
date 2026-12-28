import 'server-only'
import { API_BASE_URL, API_TIMEOUT_MS } from '@/lib/api-config'
import type { ImportDetail, ImportSummary, StatementValues } from '../types'

export interface ApiError {
  detail?: string
}

/** `status` is 0 when the API could not be reached. */
export type ApiResult<T> =
  | { ok: true; data: T }
  | { ok: false; status: number; error?: ApiError }

async function call<T>(
  accessToken: string,
  locale: Locale,
  path: string,
  { method = 'GET', json, form }: { method?: string; json?: unknown; form?: FormData } = {},
): Promise<ApiResult<T>> {
  try {
    const response = await fetch(`${API_BASE_URL}/member/imports/${path}`, {
      method,
      cache: 'no-store',
      signal: AbortSignal.timeout(API_TIMEOUT_MS),
      headers: {
        Authorization: `Bearer ${accessToken}`,
        'Accept-Language': locale,
        ...(json !== undefined && { 'Content-Type': 'application/json' }),
      },
      body: form ?? (json === undefined ? undefined : JSON.stringify(json)),
    })
    if (response.ok) return { ok: true, data: (await response.json()) as T }
    if (response.status >= 500) {
      console.error(`Import request failed: ${method} returned ${response.status}`)
      return { ok: false, status: response.status }
    }
    const error = (await response.json().catch(() => undefined)) as ApiError | undefined
    return { ok: false, status: response.status, error }
  } catch (error) {
    console.error('Import request failed', error)
    return { ok: false, status: 0 }
  }
}

/** Identifiers come from the browser, so they must not reach other API paths. */
async function callImport(
  accessToken: string,
  locale: Locale,
  publicId: string,
  action = '',
  options?: Parameters<typeof call>[3],
): Promise<ApiResult<ImportDetail>> {
  if (!/^[a-zA-Z0-9]+$/.test(publicId)) return { ok: false, status: 404 }
  return call(accessToken, locale, `${publicId}/${action}`, options)
}

export const listImports = (accessToken: string, locale: Locale) =>
  call<ImportSummary[]>(accessToken, locale, '')

export function uploadStatement(accessToken: string, locale: Locale, file: File) {
  const form = new FormData()
  form.set('file', file)
  return call<ImportDetail>(accessToken, locale, '', { method: 'POST', form })
}

export const getImport = (accessToken: string, locale: Locale, publicId: string) =>
  callImport(accessToken, locale, publicId)

export const saveReview = (
  accessToken: string,
  locale: Locale,
  publicId: string,
  json: { revision: number; values: StatementValues },
) => callImport(accessToken, locale, publicId, 'review/', { method: 'PUT', json })

export const confirmImport = (
  accessToken: string,
  locale: Locale,
  publicId: string,
  json: { revision: number; acknowledged_warnings: string[] },
) => callImport(accessToken, locale, publicId, 'confirm/', { method: 'POST', json })

export const retryImport = (accessToken: string, locale: Locale, publicId: string) =>
  callImport(accessToken, locale, publicId, 'retry/', { method: 'POST' })

export const discardImport = (accessToken: string, locale: Locale, publicId: string) =>
  callImport(accessToken, locale, publicId, 'discard/', { method: 'POST' })
