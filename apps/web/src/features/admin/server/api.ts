import 'server-only'
import { cache } from 'react'
import { memberApi } from '@/features/auth/server/member-api'
import type { ApiResult } from '@/features/auth/server/member-api'
import type {
  AdminImport,
  AdminImportDetail,
  AuditTrailEvent,
  ImportView,
  Overview,
  Paged,
} from '../types'

export const getOverview = cache(() => memberApi<Overview>('/admin/imports/overview/'))

export const listAllImports = cache((view: ImportView, page: number) =>
  memberApi<Paged<AdminImport>>(`/admin/imports/?view=${view}&page=${page}`),
)

export const getAnyImport = cache(
  async (publicId: string): Promise<ApiResult<AdminImportDetail>> => {
    // Comes from the address bar, so it must not reach other API paths.
    if (!/^[a-zA-Z0-9]+$/.test(publicId)) return { ok: false, status: 404 }
    return memberApi(`/admin/imports/${publicId}/`)
  },
)

export const listAuditEvents = cache((page: number) =>
  memberApi<Paged<AuditTrailEvent>>(`/admin/audit-events/?page=${page}`),
)
