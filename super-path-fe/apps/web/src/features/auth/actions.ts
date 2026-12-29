'use server'

import { cookies } from 'next/headers'
import { redirect } from 'next/navigation'
import { isLocale, LOCALE_COOKIE } from '@/lib/i18n'
import { getI18n } from '@/lib/i18n-server'
import { clearSession, REFRESH_COOKIE, writeSession } from '@/lib/session'
import { login, logout, register } from './server/api'
import type { LoginResult, RegisterResult } from './server/api'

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

export interface RegisterState {
  username: string
  error?: string
  /** By the name of the input. */
  fieldErrors?: Record<string, string>
}

export async function registerAction(
  _previous: RegisterState,
  formData: FormData,
): Promise<RegisterState> {
  const { t, locale } = await getI18n()
  const [username, password, confirmation] = ['username', 'password', 'confirm_password'].map(
    (name) => String(formData.get(name) ?? ''),
  )
  // The API never sees the confirmation. It decides everything else.
  if (password !== confirmation) {
    return { username, fieldErrors: { confirm_password: t('The passwords do not match.') } }
  }

  let result: RegisterResult
  try {
    result = await register(username, password, locale)
  } catch (error) {
    console.error('Registration request failed', error)
    return { username, error: t('Unable to reach SuperPath. Please try again.') }
  }
  if (!result.ok) return { username, fieldErrors: result.fieldErrors }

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
