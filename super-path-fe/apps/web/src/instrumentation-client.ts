import { loading, pageUrl } from '@/lib/loading'

/** Called by Next.js for every link, router.push and back or forward. */
export function onRouterTransitionStart(href: string) {
  const { pathname, searchParams } = new URL(href, window.location.href)
  loading.navigationStarted(pageUrl(pathname, searchParams))
}
