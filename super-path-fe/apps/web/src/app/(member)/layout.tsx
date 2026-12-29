import { Suspense } from 'react'
import type { ReactNode } from 'react'
import { AppHeader } from '@/features/auth/components/AppHeader'
import { HeaderForRole } from '@/features/auth/components/HeaderForRole'
import { getI18n } from '@/lib/i18n-server'

export default async function MemberLayout({ children }: { children: ReactNode }) {
  const { t } = await getI18n()
  return (
    <div className="mx-auto max-w-6xl space-y-8 px-4 pb-16 sm:px-6 lg:px-8">
      <a
        href="#content"
        className="sr-only rounded-lg bg-primary text-sm text-primary-foreground focus:not-sr-only focus:absolute focus:top-3 focus:z-20 focus:px-3 focus:py-2"
      >
        {t('Skip to content')}
      </a>
      <Suspense fallback={<AppHeader loading />}>
        <HeaderForRole />
      </Suspense>
      <main id="content" tabIndex={-1} className="space-y-8 outline-none">{children}</main>
    </div>
  )
}
