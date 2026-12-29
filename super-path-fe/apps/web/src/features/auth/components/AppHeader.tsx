'use client'

import { useActionState } from 'react'
import Link from 'next/link'
import { usePathname } from 'next/navigation'
import { Button, SuAlert, SuBrandMark } from '@superpath/ui'
import type { Me } from '@/lib/api-schema'
import type { MessageKey } from '@/lib/i18n'
import { useI18n } from '@/lib/i18n-client'
import { useLoading } from '@/lib/loading-client'
import { logoutAction } from '../actions'
import { LanguageSelect } from './LanguageSelect'

type NavLink = { href: string; label: MessageKey }

const MEMBER_LINKS: NavLink[] = [
  { href: '/', label: 'Account' },
  { href: '/imports', label: 'Statements' },
  { href: '/calculator', label: 'Calculator' },
]

/**
 * No links while the role is `loading`, so that none appear and vanish again. If it
 * cannot be read, `me` is missing and the member links are shown.
 */
export function AppHeader({ me, loading = false }: { me?: Me; loading?: boolean }) {
  const { t } = useI18n()
  const pathname = usePathname()
  const links = [
    ...(!loading && (!me || me.has_member_account || !me.can_monitor_imports)
      ? MEMBER_LINKS
      : []),
    ...(me?.can_monitor_imports ? [{ href: '/admin', label: 'Imports' } as const] : []),
    ...(me?.can_view_import_audit
      ? [{ href: '/admin/audit', label: 'Audit history' } as const]
      : []),
  ]
  // The most specific link wins, so /admin/audit does not also mark /admin.
  const currentHref = links
    .filter(({ href }) => pathname === href || (href !== '/' && pathname.startsWith(`${href}/`)))
    .sort((a, b) => b.href.length - a.href.length)[0]?.href
  const [state, action, pending] = useActionState(logoutAction, { error: '' })
  useLoading(pending)

  return (
    <header className="flex flex-wrap items-center justify-between gap-4 border-b border-border py-4">
      <div className="flex flex-wrap items-center gap-x-6 gap-y-2">
        <SuBrandMark size="sm" />
        <nav aria-label={t('Main')} className="flex flex-wrap gap-1">
          {links.map(({ href, label }) => (
            <Link
              key={href}
              href={href}
              aria-current={href === currentHref ? 'page' : undefined}
              className="rounded-lg px-2.5 py-1.5 text-sm text-muted-foreground hover:bg-muted aria-[current]:bg-muted aria-[current]:font-medium aria-[current]:text-foreground"
            >
              {t(label)}
            </Link>
          ))}
        </nav>
      </div>
      <div className="flex items-center gap-3">
        <LanguageSelect />
        <form action={action}>
          <Button type="submit" variant="outline" disabled={pending}>
            {t('Sign out')}
          </Button>
        </form>
      </div>
      {state.error && (
        <div className="w-full">
          <SuAlert tone="error" message={state.error} />
        </div>
      )}
    </header>
  )
}
