'use client'

import { useActionState } from 'react'
import Link from 'next/link'
import { usePathname } from 'next/navigation'
import { logoutAction } from '../actions'
import { LanguageSelect } from './LanguageSelect'

const LINKS: { href: string; label: MessageKey }[] = [
  { href: '/', label: 'Account' },
  { href: '/imports', label: 'Statements' },
  { href: '/calculator', label: 'Calculator' },
]

export function AppHeader() {
  const { t } = useI18n()
  const pathname = usePathname()
  const [state, action, pending] = useActionState(logoutAction, { error: '' })

  return (
    <header className="flex flex-wrap items-center justify-between gap-4 border-b border-border py-4">
      <div className="flex flex-wrap items-center gap-x-6 gap-y-2">
        <SuBrandMark size="sm" />
        <nav aria-label={t('Main')} className="flex gap-1">
          {LINKS.map(({ href, label }) => {
            const current =
              href === '/' ? pathname === href : pathname.startsWith(href)
            return (
              <Link
                key={href}
                href={href}
                aria-current={current ? 'page' : undefined}
                className="rounded-lg px-2.5 py-1.5 text-sm text-muted-foreground hover:bg-muted aria-[current]:bg-muted aria-[current]:font-medium aria-[current]:text-foreground"
              >
                {t(label)}
              </Link>
            )
          })}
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
