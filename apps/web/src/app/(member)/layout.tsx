import type { ReactNode } from 'react'
import { AppHeader } from '@/features/auth/components/AppHeader'

export default function MemberLayout({ children }: { children: ReactNode }) {
  return (
    <div className="mx-auto max-w-6xl space-y-8 px-4 pb-16 sm:px-6 lg:px-8">
      <AppHeader />
      <main className="space-y-8">{children}</main>
    </div>
  )
}
