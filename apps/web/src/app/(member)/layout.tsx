import { Suspense } from 'react'
import type { ReactNode } from 'react'
import { AppHeader } from '@/features/auth/components/AppHeader'
import { HeaderForRole } from '@/features/auth/components/HeaderForRole'

export default function MemberLayout({ children }: { children: ReactNode }) {
  return (
    <div className="mx-auto max-w-6xl space-y-8 px-4 pb-16 sm:px-6 lg:px-8">
      <Suspense fallback={<AppHeader loading />}>
        <HeaderForRole />
      </Suspense>
      <main className="space-y-8">{children}</main>
    </div>
  )
}
