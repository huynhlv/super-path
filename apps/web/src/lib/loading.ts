/**
 * What the app is waiting for. `GlobalLoading` covers the screen while there is
 * anything. Outside React, because Next.js reports navigation from outside it.
 */
export function createLoading() {
  let requests = 0
  let navigating = false
  let currentUrl = ''
  const listeners = new Set<() => void>()
  const notify = () => listeners.forEach((listener) => listener())

  return {
    isActive: () => navigating || requests > 0,
    subscribe(listener: () => void) {
      listeners.add(listener)
      return () => {
        listeners.delete(listener)
      }
    },
    /** Returns the function that hides it again. */
    show() {
      let shown = true
      requests += 1
      notify()
      return () => {
        if (!shown) return
        shown = false
        requests -= 1
        notify()
      }
    },
    navigationStarted(url: string) {
      // A link to the page already shown never arrives anywhere.
      navigating = url !== currentUrl
      notify()
    },
    navigationEnded(url: string) {
      currentUrl = url
      navigating = false
      notify()
    },
  }
}

export const loading = createLoading()

/** One spelling for each address, without its #hash. */
export function pageUrl(pathname: string, params: URLSearchParams) {
  const query = params.toString()
  return query ? `${pathname}?${query}` : pathname
}
