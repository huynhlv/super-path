import 'server-only'

export interface SessionTokens {
  access: string
  accessMaxAge: number
  refresh: string
  refreshMaxAge: number
}

// Cookies are shared between ports on localhost, so these names must differ
// from the API's own `superpath_refresh`.
export const ACCESS_COOKIE = 'superpath_next_access'
export const REFRESH_COOKIE = 'superpath_next_refresh'

const options = {
  httpOnly: true,
  secure: process.env.NODE_ENV === 'production',
  sameSite: 'lax',
  path: '/',
} as const

interface CookieWriter {
  set(
    name: string,
    value: string,
    attributes: typeof options & { maxAge: number },
  ): unknown
}

export function writeSession(cookies: CookieWriter, tokens: SessionTokens) {
  cookies.set(ACCESS_COOKIE, tokens.access, { ...options, maxAge: tokens.accessMaxAge })
  cookies.set(REFRESH_COOKIE, tokens.refresh, { ...options, maxAge: tokens.refreshMaxAge })
}

export function clearSession(cookies: CookieWriter) {
  cookies.set(ACCESS_COOKIE, '', { ...options, maxAge: 0 })
  cookies.set(REFRESH_COOKIE, '', { ...options, maxAge: 0 })
}
