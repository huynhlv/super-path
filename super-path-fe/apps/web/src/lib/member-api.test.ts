import { inspect } from 'node:util'
import { beforeEach, expect, test, vi } from 'vitest'
import { memberApi } from './member-api'
import { ACCESS_COOKIE, REFRESH_COOKIE } from './session'

const jar = vi.hoisted(() => new Map<string, string>())
vi.mock('next/headers', () => ({
  cookies: async () => ({
    has: (name: string) => jar.has(name),
    get: (name: string) => (jar.has(name) ? { value: jar.get(name) } : undefined),
  }),
  headers: async () => new Headers({ 'accept-language': 'vi' }),
}))
vi.mock('next/navigation', () => ({
  redirect: (url: string) => {
    throw new Error(`redirect ${url}`)
  },
}))

const fetchMock = vi.fn<typeof fetch>()
const reply = (status: number, body: unknown) =>
  fetchMock.mockResolvedValueOnce(new Response(JSON.stringify(body), { status }))

beforeEach(() => {
  vi.stubGlobal('fetch', fetchMock)
  vi.spyOn(console, 'error').mockImplementation(() => {})
  fetchMock.mockReset()
  jar.clear()
  jar.set(ACCESS_COOKIE, 'token')
})

test('sends the token, language and body', async () => {
  reply(200, { a: 1 })

  const result = await memberApi('/member/x/', { method: 'PUT', json: { b: 2 } })

  expect(result).toEqual({ ok: true, data: { a: 1 } })
  const [url, init] = fetchMock.mock.calls[0]
  expect(url).toMatch(/\/api\/v1\/member\/x\/$/)
  expect(init).toMatchObject({ method: 'PUT', body: '{"b":2}', cache: 'no-store' })
  expect(Object.fromEntries(new Headers(init?.headers))).toEqual({
    accept: 'application/json',
    authorization: 'Bearer token',
    'accept-language': 'vi',
    'content-type': 'application/json',
  })
})

test('an ended session goes to the login page', async () => {
  reply(401, {})
  await expect(memberApi('/x/')).rejects.toThrow('redirect /login?expired')

  jar.clear()
  await expect(memberApi('/x/')).rejects.toThrow('redirect /login')
  expect(fetchMock).toHaveBeenCalledOnce()
})

test('refusals carry the API messages, and only text', async () => {
  reply(409, { detail: 'Changed' })
  expect(await memberApi('/x/')).toEqual({ ok: false, status: 409, detail: 'Changed' })

  reply(400, { values: { fees_cents: ['Invalid'], rows: { 1: { name: ['Too long'] } } } })
  expect(await memberApi('/x/')).toEqual({
    ok: false,
    status: 400,
    fieldErrors: { 'values.fees_cents': 'Invalid', 'values.rows.1.name': 'Too long' },
  })
})

test('an unavailable API is a result, not an exception', async () => {
  const unavailable = { ok: false, status: 0 }
  fetchMock.mockRejectedValueOnce(new Error('down'))
  expect(await memberApi('/x/')).toEqual(unavailable)

  reply(503, {})
  expect(await memberApi('/x/')).toEqual({ ok: false, status: 503 })

  fetchMock.mockResolvedValueOnce(new Response('<html>'))
  expect(await memberApi('/x/')).toEqual(unavailable)

  // Signed in, but the proxy could not renew the access token.
  jar.clear()
  jar.set(REFRESH_COOKIE, 'refresh')
  expect(await memberApi('/x/')).toEqual(unavailable)
})

test('a failed request does not log the token', async () => {
  fetchMock.mockRejectedValueOnce(new Error('down'))
  await memberApi('/x/')

  const logged = inspect(vi.mocked(console.error).mock.calls, { showHidden: true, depth: 9 })
  expect(logged).toContain('down')
  expect(logged).not.toContain('Bearer')
})
