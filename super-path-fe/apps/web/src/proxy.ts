import { NextResponse } from 'next/server'
import type { NextRequest } from 'next/server'
import { refreshOnce } from './features/auth/server/refresh-once'
import {
  ACCESS_COOKIE,
  clearSession,
  REFRESH_COOKIE,
  writeSession,
} from './lib/session'
import type { SessionTokens } from './lib/session'

// The pages for visitors. Members are sent to their account instead.
const SIGNED_OUT_PAGES = ['/login', '/register']

/**
 * Renews the session before a page renders, because Server Components cannot
 * set cookies, and sends visitors to the right page. This is not the security
 * boundary: the API checks the access token on every request.
 */
export async function proxy(request: NextRequest) {
  const { pathname, searchParams } = request.nextUrl
  const isPageLoad = request.method === 'GET' || request.method === 'HEAD'
  const onSignedOutPage = SIGNED_OUT_PAGES.includes(pathname)
  const refresh = request.cookies.get(REFRESH_COOKIE)?.value

  let signedIn = request.cookies.has(ACCESS_COOKIE)
  let renewed: SessionTokens | null = null
  let ended = false

  if (pathname === '/login' && isPageLoad && searchParams.has('expired')) {
    // The API rejected an access token that had not expired yet.
    signedIn = false
    ended = true
  } else if (!signedIn && refresh) {
    try {
      renewed = await refreshOnce(refresh)
      signedIn = renewed !== null
      ended = renewed === null
    } catch {
      // The API is unavailable. Keep the session; the page offers a retry.
      return NextResponse.next()
    }
  }

  // Let the page or action behind this request see the new cookies too.
  if (renewed) {
    request.cookies.set(ACCESS_COOKIE, renewed.access)
    request.cookies.set(REFRESH_COOKIE, renewed.refresh)
  } else if (ended) {
    request.cookies.delete(ACCESS_COOKIE)
    request.cookies.delete(REFRESH_COOKIE)
  }

  let response = NextResponse.next({ request: { headers: request.headers } })
  // Server actions are POSTs and decide for themselves where to go next.
  if (isPageLoad && signedIn === onSignedOutPage) {
    const target = onSignedOutPage ? '/' : ended ? '/login?expired' : '/login'
    response = NextResponse.redirect(new URL(target, request.url))
  }

  if (renewed) writeSession(response.cookies, renewed)
  else if (ended) clearSession(response.cookies)
  return response
}

export const config = {
  matcher: ['/((?!_next/static|_next/image|favicon.svg).*)'],
}
