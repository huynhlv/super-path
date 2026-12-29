'use client'

import { useEffect, useSyncExternalStore } from 'react'
import { usePathname, useSearchParams } from 'next/navigation'
import { SuLoadingOverlay } from '@superpath/ui'
import { loading, pageUrl } from './loading'

/** Covers the screen while `active`, such as while a server action is pending. */
export function useLoading(active: boolean) {
  useEffect(() => (active ? loading.show() : undefined), [active])
}

/** The app's one loading screen. Navigation shows it without any other code. */
export function GlobalLoading() {
  const active = useSyncExternalStore(loading.subscribe, loading.isActive, () => false)
  const url = pageUrl(usePathname(), new URLSearchParams(useSearchParams()))

  useEffect(() => loading.navigationEnded(url), [url])

  return <SuLoadingOverlay open={active} />
}
