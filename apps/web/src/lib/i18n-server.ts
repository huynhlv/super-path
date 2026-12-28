import 'server-only'
import { cookies, headers } from 'next/headers'
import { createI18n, LOCALE_COOKIE, resolveLocale } from './i18n'

export async function getI18n() {
  const saved = (await cookies()).get(LOCALE_COOKIE)?.value
  return createI18n(resolveLocale(saved, (await headers()).get('accept-language')))
}
