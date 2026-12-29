import 'server-only'
import { ofetch } from 'ofetch'
import { API_BASE_URL, API_TIMEOUT_MS } from './api-config'

/**
 * The only way to reach the API. Returns the parsed body and throws a `FetchError`
 * on failure. Knows nothing about sessions; features should use `memberApi` instead.
 */
export const $fetch = ofetch.create({
  baseURL: API_BASE_URL,
  cache: 'no-store',
  retry: false,
  responseType: 'json',
  onRequest({ options }) {
    // Unlike the `timeout` option, a signal also covers reading the body.
    options.signal ??= AbortSignal.timeout(API_TIMEOUT_MS)
  },
  onResponse({ response }) {
    // ofetch passes text that is not JSON through as a string.
    const isJson = typeof response._data === 'object' && response._data !== null
    if (response.ok && response.status !== 204 && !isJson) {
      throw new Error(`The API returned ${response.status} without a JSON body`)
    }
  },
})
