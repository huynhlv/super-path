import 'server-only'
import type { FetchResponse } from 'ofetch'
import { flattenErrors } from '@/lib/api-errors'
import { $fetch } from '@/lib/fetch'
import type { Locale } from '@/lib/i18n'
import type { SessionTokens } from '@/lib/session'

const TRUSTED_ORIGIN = process.env.API_TRUSTED_ORIGIN || 'http://localhost:5173'

const API_REFRESH_COOKIE = 'superpath_refresh'
// Stop using an access token slightly before the API stops accepting it.
const EXPIRY_MARGIN_SECONDS = 30

export type LoginResult =
  | { ok: true; tokens: SessionTokens }
  | { ok: false; message: string | null }

export type RegisterResult =
  | { ok: true; tokens: SessionTokens }
  | { ok: false; fieldErrors: Record<string, string> }

/**
 * POST to a Django auth endpoint, which exchanges refresh tokens as cookies.
 * Resolves for every status, so callers must check it.
 */
function post(
  path: string,
  { refresh, json, locale }: { refresh?: string; json?: object; locale?: Locale },
) {
  return $fetch.raw<unknown>(path, {
    method: 'POST',
    body: json,
    ignoreResponseError: true,
    headers: {
      Origin: TRUSTED_ORIGIN,
      ...(locale && { 'Accept-Language': locale }),
      ...(refresh && { Cookie: `${API_REFRESH_COOKIE}=${refresh}` }),
    },
  })
}

function secondsUntilExpiry(jwt: string) {
  const payload = JSON.parse(
    Buffer.from(jwt.split('.')[1], 'base64url').toString(),
  ) as { exp: number }
  return Math.floor(payload.exp - Date.now() / 1000)
}

function readTokens(response: FetchResponse<unknown>): SessionTokens {
  const { access } = response._data as { access: string }
  const refresh = response.headers
    .getSetCookie()
    .find((cookie) => cookie.startsWith(`${API_REFRESH_COOKIE}=`))
    ?.split(';')[0]
    .slice(API_REFRESH_COOKIE.length + 1)
  if (!refresh) throw new Error('The API did not return a refresh cookie')
  return {
    access,
    accessMaxAge: Math.max(1, secondsUntilExpiry(access) - EXPIRY_MARGIN_SECONDS),
    refresh,
    refreshMaxAge: secondsUntilExpiry(refresh),
  }
}

/** Throws when the API is unreachable or fails; rejected credentials are a result. */
export async function login(
  username: string,
  password: string,
  locale: Locale,
): Promise<LoginResult> {
  const response = await post('/auth/login/', { json: { username, password }, locale })
  if (response.ok) return { ok: true, tokens: readTokens(response) }
  // 429: too many failed attempts. Like 400 and 401, its message is for the member.
  if (![400, 401, 429].includes(response.status)) {
    throw new Error(`Login failed (${response.status})`)
  }
  const body = response._data as { detail?: string } | undefined
  return { ok: false, message: body?.detail ?? null }
}

/** Creates a member and signs them in. Throws when the API is unreachable or fails. */
export async function register(
  username: string,
  password: string,
  locale: Locale,
): Promise<RegisterResult> {
  const response = await post('/auth/register/', { json: { username, password }, locale })
  if (response.ok) return { ok: true, tokens: readTokens(response) }
  if (response.status !== 400) throw new Error(`Registration failed (${response.status})`)
  return { ok: false, fieldErrors: flattenErrors(response._data) }
}

/** Resolves to null when the session is no longer valid. */
export async function refreshSession(refresh: string): Promise<SessionTokens | null> {
  const response = await post('/auth/refresh/', { refresh })
  if (response.status === 401) return null
  if (!response.ok) throw new Error(`Session refresh failed (${response.status})`)
  return readTokens(response)
}

export async function logout(refresh: string) {
  const response = await post('/auth/logout/', { refresh })
  if (!response.ok) throw new Error(`Logout failed (${response.status})`)
}
