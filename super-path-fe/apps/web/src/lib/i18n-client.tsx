'use client'

import { createContext, useContext, useMemo } from 'react'
import type { ReactNode } from 'react'
import { createI18n } from './i18n'
import type { Locale } from './i18n'

const LocaleContext = createContext<Locale>('en')

export function LocaleProvider({
  locale,
  children,
}: {
  locale: Locale
  children: ReactNode
}) {
  return <LocaleContext.Provider value={locale}>{children}</LocaleContext.Provider>
}

export function useI18n() {
  const locale = useContext(LocaleContext)
  return useMemo(() => createI18n(locale), [locale])
}
