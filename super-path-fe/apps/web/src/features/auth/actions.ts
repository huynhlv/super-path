'use server'

import { cookies } from 'next/headers'
import { redirect } from 'next/navigation'
import { isLocale, LOCALE_COOKIE } from '@/lib/i18n'
import { getI18n } from '@/lib/i18n-server'
import { login, logout } from './server/api'
import type { LoginResult } from './server/api'
import { clearSession, REFRESH_COOKIE, writeSession } from './server/session'

export interface LoginState {
  error: string
  username: string
}

export async function loginAction(
  _previous: LoginState,
  formData: FormData,
): Promise<LoginState> {
  const { t, locale } = await getI18n()
  const username = formData.get('username')
  const password = formData.get('password')
  if (
    typeof username !== 'string' ||
    typeof password !== 'string' ||
    !username ||
    !password
  ) {
    return { error: t('Enter your username and password.'), username: '' }
  }

  let result: LoginResult
  try {
    result = await login(username, password, locale)
  } catch (error) {
    console.error('Login request failed', error)
    return { error: t('Unable to reach SuperPath. Please try again.'), username }
  }
  if (!result.ok) {
    return {
      error:
        result.message ?? t('Sign-in failed. Check your username and password.'),
      username,
    }
  }

  writeSession(await cookies(), result.tokens)
  redirect('/')
}

/** Ends the session on the API first, so a failure never looks like a sign-out. */
export async function logoutAction(): Promise<{ error: string }> {
  const { t } = await getI18n()
  const store = await cookies()
  const refresh = store.get(REFRESH_COOKIE)?.value
  if (refresh) {
    try {
      await logout(refresh)
    } catch (error) {
      console.error('Logout request failed', error)
      return {
        error: t('Unable to sign out. You are still signed in. Please try again.'),
      }
    }
  }
  clearSession(store)
  redirect('/login')
}

export async function setLocaleAction(locale: string) {
  if (!isLocale(locale)) return
  ;(await cookies()).set(LOCALE_COOKIE, locale, {
    httpOnly: true,
    sameSite: 'lax',
    path: '/',
    maxAge: 60 * 60 * 24 * 365,
  })
}
