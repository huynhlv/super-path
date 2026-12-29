import type { ReactNode } from 'react'
import { AdminError } from '@/features/admin/components/AdminError'
import { getMe } from '@/features/auth/server/me'

/** Explains a missing role once, for every admin page. The API enforces it. */
export default async function AdminLayout({ children }: { children: ReactNode }) {
  const me = await getMe()
  if (me.ok && !me.data.can_monitor_imports) {
    return <AdminError status={403} headingLevel="h1" />
  }
  return children
}
