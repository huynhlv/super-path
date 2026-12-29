import { afterEach, beforeEach, expect, test, vi } from 'vitest'
import { API_BASE_URL, API_TIMEOUT_MS } from './api-config'
import { $fetch } from './fetch'

const fetchMock = vi.fn<typeof fetch>()

beforeEach(() => {
  vi.stubGlobal('fetch', fetchMock)
  fetchMock.mockReset()
})
afterEach(() => vi.restoreAllMocks())

test('returns the parsed body from the API, uncached and with a timeout', async () => {
  const timeout = vi.spyOn(AbortSignal, 'timeout')
  fetchMock.mockResolvedValueOnce(new Response('{"a":1}'))

  expect(await $fetch('/x/')).toEqual({ a: 1 })

  const [url, init] = fetchMock.mock.calls[0]
  expect(url).toBe(`${API_BASE_URL}/x/`)
  expect(init?.cache).toBe('no-store')
  expect(timeout).toHaveBeenCalledWith(API_TIMEOUT_MS)
  expect(init?.signal).toBe(timeout.mock.results[0].value)
})

test('throws on an error status without retrying', async () => {
  fetchMock.mockResolvedValue(new Response('{}', { status: 503 }))
  await expect($fetch('/x/')).rejects.toMatchObject({ status: 503 })
  expect(fetchMock).toHaveBeenCalledOnce()
})

test('sends a form unchanged, so fetch can set its boundary', async () => {
  fetchMock.mockResolvedValueOnce(new Response('{}'))
  const body = new FormData()

  await $fetch('/x/', { method: 'POST', body })

  const init = fetchMock.mock.calls[0][1]
  expect(init?.body).toBe(body)
  expect(new Headers(init?.headers).has('Content-Type')).toBe(false)
})

test('a success must have a JSON body, unless it is a 204', async () => {
  fetchMock.mockResolvedValueOnce(new Response('<html>'))
  await expect($fetch('/x/')).rejects.toThrow('without a JSON body')

  fetchMock.mockResolvedValueOnce(new Response(null, { status: 200 }))
  await expect($fetch('/x/')).rejects.toThrow('without a JSON body')

  fetchMock.mockResolvedValueOnce(new Response(null, { status: 204 }))
  expect(await $fetch('/x/')).toBeUndefined()
})
