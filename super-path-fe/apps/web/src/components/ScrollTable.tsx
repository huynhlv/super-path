'use client'

import { useCallback, useEffect, useRef, useState } from 'react'
import { Button, SuAlert, SuDataTable } from '@superpath/ui'
import type { SuDataTableColumn } from '@superpath/ui'
import { useI18n } from '@/lib/i18n-client'
import type { CursorPage } from '@/lib/paging'

export interface ScrollTableProps<T> {
  caption: string
  columns: SuDataTableColumn<T>[]
  /** Rendered by the server. A new one replaces everything loaded so far. */
  firstPage: CursorPage<T>
  /** A server action. Null when the page could not be loaded. */
  loadPage: (cursor: string) => Promise<CursorPage<T> | null>
  getRowKey: (row: T, index: number) => string
  emptyTitle: string
  emptyDescription?: string
  /** The greatest height, so that the table scrolls and not the page. */
  className: string
}

/** A table that scrolls by itself and loads more rows as its end comes near. */
export function ScrollTable<T>({
  firstPage,
  loadPage,
  className,
  ...table
}: ScrollTableProps<T>) {
  const { t } = useI18n()
  const scroller = useRef<HTMLDivElement>(null)
  const end = useRef<HTMLDivElement>(null)
  const fresh = { firstPage, rows: firstPage.results, next: firstPage.next }
  const [list, setList] = useState(fresh)
  const [status, setStatus] = useState<'idle' | 'loading' | 'failed'>('idle')

  // For example after a language change, which also translates the rows.
  if (list.firstPage !== firstPage) {
    setList(fresh)
    setStatus('idle')
  }

  const { next } = list
  const loadMore = useCallback(async () => {
    if (!next) return
    setStatus('loading')
    const page = await loadPage(next).catch(() => null)
    setStatus(page ? 'idle' : 'failed')
    if (!page) return
    // Ignored if the list was replaced in the meantime.
    setList((current) =>
      current.next === next
        ? { ...current, rows: [...current.rows, ...page.results], next: page.next }
        : current,
    )
  }, [next, loadPage])

  useEffect(() => {
    if (!next || status !== 'idle' || !end.current) return
    const observer = new IntersectionObserver(
      ([entry]) => {
        if (entry.isIntersecting) void loadMore()
      },
      { root: scroller.current, rootMargin: '0px 0px 200px 0px' },
    )
    observer.observe(end.current)
    return () => observer.disconnect()
  }, [next, status, loadMore])

  if (!list.rows.length) return <SuDataTable {...table} data={[]} />
  return (
    <div
      ref={scroller}
      role="region"
      aria-label={table.caption}
      // Lets the keyboard scroll it.
      tabIndex={0}
      className={`relative overflow-auto rounded-xl border border-border bg-card outline-none focus-visible:ring-2 focus-visible:ring-ring ${className}`}
    >
      <SuDataTable
        {...table}
        data={list.rows}
        // This element scrolls instead, which the fixed header depends on.
        className="overflow-visible rounded-none border-0 **:data-[slot=table-container]:overflow-visible [&_th]:sticky [&_th]:top-0 [&_th]:z-10 [&_th]:bg-muted"
      />
      <div ref={end} />
      <div role="status" className="sticky left-0 text-center text-sm text-muted-foreground">
        {status === 'loading' && <p className="py-3">{t('Loading…')}</p>}
      </div>
      {status === 'failed' && (
        <SuAlert
          tone="error"
          className="sticky bottom-0 left-0 z-10 rounded-none bg-card border-x-0 border-b-0"
          message={t('Unable to load more rows.')}
          action={
            <Button variant="outline" onClick={() => void loadMore()}>
              {t('Try again')}
            </Button>
          }
        />
      )}
    </div>
  )
}
