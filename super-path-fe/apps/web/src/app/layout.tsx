import type { Metadata } from 'next'
import type { ReactNode } from 'react'
import { LocaleProvider } from '@/lib/i18n-client'
import { getI18n } from '@/lib/i18n-server'
import { GlobalLoading } from '@/lib/loading-client'
import './globals.css'

export async function generateMetadata(): Promise<Metadata> {
  const { t } = await getI18n()
  return {
    title: { default: 'SuperPath', template: '%s | SuperPath' },
    description: t(
      'A demonstration superannuation member platform with synthetic data. Not financial advice.',
    ),
    icons: '/favicon.svg',
  }
}

export default async function RootLayout({ children }: { children: ReactNode }) {
  const { locale } = await getI18n()
  return (
    // Browser extensions add attributes to <html> before React hydrates.
    <html lang={locale} suppressHydrationWarning>
      <body>
        <LocaleProvider locale={locale}>
          {children}
          <GlobalLoading />
        </LocaleProvider>
      </body>
    </html>
  )
}
