import { beforeEach, expect, test, vi } from 'vitest'
import { login, logout, refreshSession, register } from './api'

const fetchMock = vi.fn<typeof fetch>()

const jwt = (secondsLeft: number) => {
  const exp = Math.floor(Date.now() / 1000) + secondsLeft
  return `x.${Buffer.from(JSON.stringify({ exp })).toString('base64url')}.x`
}
const access = jwt(300)
const refresh = jwt(3600)

const reply = (status: number, body: unknown, headers?: Record<string, string>) =>
  fetchMock.mockResolvedValueOnce(new Response(JSON.stringify(body), { status, headers }))
const replyWithTokens = () =>
  reply(200, { access }, { 'Set-Cookie': `superpath_refresh=${refresh}; HttpOnly; Path=/` })

beforeEach(() => {
  vi.stubGlobal('fetch', fetchMock)
  fetchMock.mockReset()
})

test('login returns the tokens and sends the trusted origin', async () => {
  replyWithTokens()

  const result = await login('alex', 'secret', 'vi')

  expect(result).toMatchObject({ ok: true, tokens: { access, refresh } })
  const [url, init] = fetchMock.mock.calls[0]
  expect(url).toMatch(/\/api\/v1\/auth\/login\/$/)
  expect(init).toMatchObject({
    method: 'POST',
    body: '{"username":"alex","password":"secret"}',
  })
  const headers = new Headers(init?.headers)
  expect(headers.get('Origin')).toBe('http://localhost:5173')
  expect(headers.get('Accept-Language')).toBe('vi')
  expect(headers.get('Content-Type')).toBe('application/json')
  expect(headers.has('Authorization')).toBe(false)
})

test.each([400, 401, 429])('a login refused with %i carries the API message', async (status) => {
  reply(status, { detail: 'No' })
  expect(await login('alex', 'wrong', 'en')).toEqual({ ok: false, message: 'No' })
})

test('login throws when the API fails, is unreachable or sends no refresh cookie', async () => {
  reply(503, {})
  await expect(login('alex', 'secret', 'en')).rejects.toThrow('Login failed (503)')

  fetchMock.mockRejectedValueOnce(new Error('down'))
  await expect(login('alex', 'secret', 'en')).rejects.toThrow('down')

  reply(200, { access })
  await expect(login('alex', 'secret', 'en')).rejects.toThrow('refresh cookie')
})

test('register reports the API messages by field', async () => {
  reply(400, { username: ['Taken'] })
  expect(await register('alex', 'secret', 'en')).toEqual({
    ok: false,
    fieldErrors: { username: 'Taken' },
  })
})

test('refresh sends the cookie, and an ended session is null', async () => {
  replyWithTokens()
  expect(await refreshSession('old')).toMatchObject({ access, refresh })
  const headers = new Headers(fetchMock.mock.calls[0][1]?.headers)
  expect(headers.get('Cookie')).toBe('superpath_refresh=old')

  reply(401, {})
  expect(await refreshSession('old')).toBeNull()

  reply(500, {})
  await expect(refreshSession('old')).rejects.toThrow('Session refresh failed (500)')
})

test('logout accepts an empty response', async () => {
  fetchMock.mockResolvedValueOnce(new Response(null, { status: 204 }))
  await expect(logout('old')).resolves.toBeUndefined()

  reply(500, {})
  await expect(logout('old')).rejects.toThrow('Logout failed (500)')
})
