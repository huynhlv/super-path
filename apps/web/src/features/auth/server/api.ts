import 'server-only'
import { API_BASE_URL, API_TIMEOUT_MS } from '@/lib/api-config'

const TRUSTED_ORIGIN = process.env.API_TRUSTED_ORIGIN || 'http://localhost:5173'

const API_REFRESH_COOKIE = 'superpath_refresh'
// Stop using an access token slightly before the API stops accepting it.
const EXPIRY_MARGIN_SECONDS = 30

export interface SessionTokens {
  access: string
  accessMaxAge: number
  refresh: string
  refreshMaxAge: number
}

export type LoginResult =
  | { ok: true; tokens: SessionTokens }
  | { ok: false; message: string | null }

/** POST to a Django auth endpoint, which exchanges refresh tokens as cookies. */
function post(
  path: string,
  { refresh, json, locale }: { refresh?: string; json?: unknown; locale?: Locale },
) {
  return fetch(`${API_BASE_URL}${path}`, {
    method: 'POST',
    cache: 'no-store',
    signal: AbortSignal.timeout(API_TIMEOUT_MS),
    headers: {
      Origin: TRUSTED_ORIGIN,
      ...(refresh && { Cookie: `${API_REFRESH_COOKIE}=${refresh}` }),
      ...(json !== undefined && { 'Content-Type': 'application/json' }),
      ...(locale && { 'Accept-Language': locale }),
    },
    body: json === undefined ? undefined : JSON.stringify(json),
  })
}

function secondsUntilExpiry(jwt: string) {
  const payload = JSON.parse(
    Buffer.from(jwt.split('.')[1], 'base64url').toString(),
  ) as { exp: number }
  return Math.floor(payload.exp - Date.now() / 1000)
}

async function readTokens(response: Response): Promise<SessionTokens> {
  const { access } = (await response.json()) as { access: string }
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
  const response = await post('/auth/token/', { json: { username, password }, locale })
  if (response.ok) return { ok: true, tokens: await readTokens(response) }
  // 429: too many failed attempts. Like 400 and 401, its message is for the member.
  if (![400, 401, 429].includes(response.status)) {
    throw new Error(`Login failed (${response.status})`)
  }
  const body = (await response.json().catch(() => ({}))) as { detail?: string }
  return { ok: false, message: body.detail ?? null }
}

/** Resolves to null when the session is no longer valid. */
export async function refreshSession(refresh: string): Promise<SessionTokens | null> {
  const response = await post('/auth/token/refresh/', { refresh })
  if (response.status === 401) return null
  if (!response.ok) throw new Error(`Session refresh failed (${response.status})`)
  return readTokens(response)
}

export async function logout(refresh: string) {
  const response = await post('/auth/logout/', { refresh })
  if (!response.ok) throw new Error(`Logout failed (${response.status})`)
}
