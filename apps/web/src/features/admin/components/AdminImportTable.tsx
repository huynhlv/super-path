'use client'

import { useCallback } from 'react'
import Link from 'next/link'
import { ImportStatusBadge } from '@/features/imports/components/ImportStatusBadge'
import { ScrollTable } from '@/features/paging/ScrollTable'
import type { CursorPage } from '@/lib/paging'
import { loadImports } from '../actions'
import type { AdminImport, ImportView } from '../types'

export interface AdminImportTableProps {
  view: ImportView
  firstPage: CursorPage<AdminImport>
}

export function AdminImportTable({ view, firstPage }: AdminImportTableProps) {
  const { t, formatDateTime } = useI18n()
  const loadPage = useCallback((cursor: string) => loadImports(view, cursor), [view])

  const columns: SuDataTableColumn<AdminImport>[] = [
    {
      id: 'import',
      header: t('Import'),
      cellClassName: 'min-w-40 whitespace-normal',
      render: (item) => (
        <>
          <Link
            href={`/admin/imports/${item.public_id}`}
            className="font-mono font-medium underline underline-offset-4"
          >
            {item.public_id}
          </Link>
          {item.failure && (
            <p className="mt-1 text-xs text-muted-foreground">{item.failure.message}</p>
          )}
        </>
      ),
    },
    {
      id: 'status',
      header: t('Status'),
      render: (item) => <ImportStatusBadge status={item.status} />,
    },
    {
      id: 'member',
      header: t('Member reference'),
      cellClassName: 'font-mono text-xs text-muted-foreground',
      // Enough to tell members apart; the import's own page shows all of it.
      render: (item) => item.member_reference.slice(0, 8),
    },
    {
      id: 'attempts',
      header: t('Attempts'),
      align: 'right',
      cellClassName: 'tabular-nums',
      render: (item) => String(item.attempts),
    },
    {
      id: 'uploaded',
      header: t('Uploaded'),
      cellClassName: 'text-muted-foreground',
      render: (item) => formatDateTime(item.created_at),
    },
    {
      id: 'updated',
      header: t('Last change'),
      cellClassName: 'text-muted-foreground',
      render: (item) => formatDateTime(item.updated_at),
    },
  ]

  return (
    <ScrollTable
      className="max-h-[max(15rem,calc(100dvh-41rem))]"
      caption={t('Imports')}
      columns={columns}
      firstPage={firstPage}
      loadPage={loadPage}
      getRowKey={(item) => item.public_id}
      emptyTitle={t('No imports here')}
      emptyDescription={t('There are no imports with this status.')}
    />
  )
}
