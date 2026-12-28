import 'server-only'
import { cache } from 'react'
import { cookies } from 'next/headers'
import { redirect } from 'next/navigation'
import { ACCESS_COOKIE, REFRESH_COOKIE } from './session'

/**
 * The access token for this request. Sends signed-out visitors to the login page.
 * Null means the member is signed in but the proxy could not reach the API.
 */
export const getAccessToken = cache(async (): Promise<string | null> => {
  const store = await cookies()
  const token = store.get(ACCESS_COOKIE)?.value
  if (token) return token
  if (store.has(REFRESH_COOKIE)) return null
  redirect('/login')
})
