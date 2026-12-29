import { beforeEach, expect, test, vi } from 'vitest'
import { NextRequest } from 'next/server'
import { login, logout, register } from './features/auth/server/api'
import { ACCESS_COOKIE, REFRESH_COOKIE } from './lib/session'
import { proxy } from './proxy'

const fetchMock = vi.fn<typeof fetch>()

const jwt = (name: string, lifetime: number) => {
  const payload = { name, exp: Math.floor(Date.now() / 1000) + lifetime }
  return `h.${Buffer.from(JSON.stringify(payload)).toString('base64url')}.s`
}
const ACCESS = jwt('access', 900)
const REFRESH = jwt('refresh', 604_800)

const tokenResponse = () =>
  new Response(JSON.stringify({ access: ACCESS }), {
    headers: { 'Set-Cookie': `superpath_refresh=${REFRESH}; HttpOnly; Path=/api/v1/auth/` },
  })

function visit(path: string, cookies: Record<string, string> = {}, method = 'GET') {
  const cookie = Object.entries(cookies).map(([k, v]) => `${k}=${v}`).join('; ')
  return proxy(
    new NextRequest(`http://app.test${path}`, { method, headers: { cookie } }),
  )
}

const location = (response: Response) =>
  response.headers.get('location')?.replace('http://app.test', '')

beforeEach(() => {
  vi.stubGlobal('fetch', fetchMock)
  fetchMock.mockReset()
})

test('visitors are sent to the login page and members away from it', async () => {
  expect(location(await visit('/'))).toBe('/login')
  expect(location(await visit('/login'))).toBeUndefined()
  expect(location(await visit('/login', { [ACCESS_COOKIE]: 'a' }))).toBe('/')
  expect(location(await visit('/register'))).toBeUndefined()
  expect(location(await visit('/register', { [ACCESS_COOKIE]: 'a' }))).toBe('/')
  expect(location(await visit('/', { [ACCESS_COOKIE]: 'a' }))).toBeUndefined()
  expect(fetchMock).not.toHaveBeenCalled()
})

test('an expired access token is renewed into HttpOnly cookies', async () => {
  fetchMock.mockResolvedValue(tokenResponse())

  const response = await visit('/', { [REFRESH_COOKIE]: 'renew-me' })

  expect(location(response)).toBeUndefined()
  expect(new Headers(fetchMock.mock.calls[0][1]?.headers).get('cookie')).toBe(
    'superpath_refresh=renew-me',
  )
  expect(response.cookies.get(ACCESS_COOKIE)).toMatchObject({
    value: ACCESS,
    httpOnly: true,
    sameSite: 'lax',
  })
  expect(response.cookies.get(ACCESS_COOKIE)?.maxAge).toBeLessThanOrEqual(870)
  expect(response.cookies.get(REFRESH_COOKIE)).toMatchObject({
    value: REFRESH,
    httpOnly: true,
  })
})

test('requests that share a refresh token share one refresh', async () => {
  fetchMock.mockImplementation(async () => tokenResponse())
  const cookies = { [REFRESH_COOKIE]: 'shared' }

  await Promise.all([visit('/', cookies), visit('/', cookies)])
  await visit('/', cookies)

  expect(fetchMock).toHaveBeenCalledOnce()
})

test('a revoked session is cleared', async () => {
  fetchMock.mockResolvedValue(new Response('{}', { status: 401 }))

  const response = await visit('/', { [REFRESH_COOKIE]: 'revoked' })

  expect(location(response)).toBe('/login?expired')
  expect(response.cookies.get(REFRESH_COOKIE)).toMatchObject({ value: '', maxAge: 0 })
})

test('an API outage keeps the session, and the next request tries again', async () => {
  const cookies = { [REFRESH_COOKIE]: 'outage' }
  fetchMock.mockRejectedValueOnce(new Error('down'))
  const response = await visit('/', cookies)
  expect(location(response)).toBeUndefined()
  expect(response.cookies.getAll()).toEqual([])

  fetchMock.mockResolvedValueOnce(tokenResponse())
  expect((await visit('/', cookies)).cookies.has(ACCESS_COOKIE)).toBe(true)
})

test('server actions are never redirected', async () => {
  expect(location(await visit('/', {}, 'POST'))).toBeUndefined()
  expect(location(await visit('/login', { [ACCESS_COOKIE]: 'a' }, 'POST'))).toBeUndefined()
})

test('a token the API rejected early is dropped without a redirect loop', async () => {
  const response = await visit('/login?expired', { [ACCESS_COOKIE]: 'a', [REFRESH_COOKIE]: 'r' })

  expect(location(response)).toBeUndefined()
  expect(response.cookies.get(ACCESS_COOKIE)).toMatchObject({ value: '', maxAge: 0 })
})

test('login separates rejected credentials from an API failure', async () => {
  fetchMock.mockResolvedValueOnce(
    new Response(JSON.stringify({ detail: 'No match' }), { status: 401 }),
  )
  await expect(login('a', 'b', 'en')).resolves.toEqual({ ok: false, message: 'No match' })

  fetchMock.mockResolvedValueOnce(
    new Response(JSON.stringify({ detail: 'Too many' }), { status: 429 }),
  )
  await expect(login('a', 'b', 'en')).resolves.toEqual({ ok: false, message: 'Too many' })

  fetchMock.mockResolvedValueOnce(new Response('', { status: 503 }))
  await expect(login('a', 'b', 'en')).rejects.toThrow('503')
})

test('registration separates values to correct from an API failure', async () => {
  fetchMock.mockResolvedValueOnce(tokenResponse())
  await expect(register('a', 'b', 'en')).resolves.toMatchObject({
    ok: true,
    tokens: { access: ACCESS, refresh: REFRESH },
  })

  fetchMock.mockResolvedValueOnce(
    new Response(JSON.stringify({ username: ['Taken'], password: ['Short', 'Common'] }), {
      status: 400,
    }),
  )
  await expect(register('a', 'b', 'en')).resolves.toEqual({
    ok: false,
    fieldErrors: { username: 'Taken', password: 'Short' },
  })

  fetchMock.mockResolvedValueOnce(new Response('', { status: 503 }))
  await expect(register('a', 'b', 'en')).rejects.toThrow('503')
})

test('logout reports a failure', async () => {
  fetchMock.mockResolvedValueOnce(new Response(null, { status: 500 }))
  await expect(logout('r')).rejects.toThrow('500')
})
