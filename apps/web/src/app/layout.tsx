import type { Metadata } from 'next'
import type { ReactNode } from 'react'
import { LocaleProvider } from '@/lib/i18n-client'
import './globals.css'

export const metadata: Metadata = {
  title: 'SuperPath',
  icons: '/favicon.svg',
}

export default async function RootLayout({ children }: { children: ReactNode }) {
  const { locale } = await getI18n()
  return (
    <html lang={locale}>
      <body>
        <LocaleProvider locale={locale}>{children}</LocaleProvider>
      </body>
    </html>
  )
}
