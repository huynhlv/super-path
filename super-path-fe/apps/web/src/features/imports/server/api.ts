import 'server-only'
import { cache } from 'react'
import { memberApi } from '@/features/auth/server/member-api'
import type { ApiResult } from '@/features/auth/server/member-api'
import type { ApiRequest } from '@/lib/api-client'
import { isUuid } from '@/lib/uuid'
import type { ImportDetail, ImportSummary, StatementValues } from '../types'

const IMPORTS = '/member/imports/'

/** Identifiers come from the browser, so they must not reach other API paths. */
async function callImport(
  uuid: string,
  action = '',
  request?: Pick<ApiRequest, 'method' | 'json'>,
): Promise<ApiResult<ImportDetail>> {
  if (!isUuid(uuid)) return { ok: false, status: 404 }
  return memberApi(`${IMPORTS}${uuid}/${action}`, request)
}

export const listImports = cache(() => memberApi<ImportSummary[]>(IMPORTS))

export const getImport = cache((uuid: string) => callImport(uuid))

export function uploadStatement(file: File) {
  const form = new FormData()
  form.set('file', file)
  return memberApi<ImportDetail>(IMPORTS, { method: 'POST', form })
}

export const saveReview = (
  uuid: string,
  json: { revision: number; values: StatementValues },
) => callImport(uuid, 'review/', { method: 'PUT', json })

export const confirmImport = (
  uuid: string,
  json: { revision: number; acknowledged_warnings: string[] },
) => callImport(uuid, 'confirm/', { method: 'POST', json })

export const retryImport = (uuid: string) =>
  callImport(uuid, 'retry/', { method: 'POST' })

export const discardImport = (uuid: string) =>
  callImport(uuid, 'discard/', { method: 'POST' })
