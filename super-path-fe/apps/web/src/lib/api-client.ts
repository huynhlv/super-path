import 'server-only'
import { API_BASE_URL, API_TIMEOUT_MS } from './api-config'
import type { Locale } from './i18n'

export interface ApiRequest {
  method?: 'GET' | 'POST' | 'PUT' | 'PATCH' | 'DELETE'
  json?: unknown
  form?: FormData
  locale?: Locale
  headers?: Record<string, string>
}

/**
 * The only place that calls `fetch`. Knows how to reach the API but nothing about
 * sessions; features should use `memberApi` instead.
 */
export function apiFetch(
  path: string,
  { method = 'GET', json, form, locale, headers }: ApiRequest = {},
): Promise<Response> {
  return fetch(`${API_BASE_URL}${path}`, {
    method,
    cache: 'no-store',
    signal: AbortSignal.timeout(API_TIMEOUT_MS),
    headers: {
      ...(json !== undefined && { 'Content-Type': 'application/json' }),
      ...(locale && { 'Accept-Language': locale }),
      ...headers,
    },
    body: form ?? (json === undefined ? undefined : JSON.stringify(json)),
  })
}
