import 'server-only'
import { cache } from 'react'
import { memberApi } from '@/features/auth/server/member-api'
import type { ApiResult } from '@/features/auth/server/member-api'
import { withQuery } from '@/lib/paging'
import type { CursorPage } from '@/lib/paging'
import { isUuid } from '@/lib/uuid'
import type {
  AdminImport,
  AdminImportDetail,
  AuditTrailEvent,
  ImportView,
  Overview,
} from '../types'

export const getOverview = cache(() => memberApi<Overview>('/admin/imports/overview/'))

export const listAllImports = cache((view: ImportView, cursor?: string) =>
  memberApi<CursorPage<AdminImport>>(withQuery('/admin/imports/', { view, cursor })),
)

export const getAnyImport = cache(
  async (uuid: string): Promise<ApiResult<AdminImportDetail>> => {
    // Comes from the address bar, so it must not reach other API paths.
    if (!isUuid(uuid)) return { ok: false, status: 404 }
    return memberApi(`/admin/imports/${uuid}/`)
  },
)

export const listAuditEvents = cache((cursor?: string) =>
  memberApi<CursorPage<AuditTrailEvent>>(withQuery('/admin/audit-events/', { cursor })),
)
