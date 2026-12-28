import 'server-only'
import { cache } from 'react'
import { memberApi } from '@/features/auth/server/member-api'
import type { ApiResult } from '@/features/auth/server/member-api'
import type { ApiRequest } from '@/lib/api-client'
import type { ImportDetail, ImportSummary, StatementValues } from '../types'

const IMPORTS = '/member/imports/'

/** Identifiers come from the browser, so they must not reach other API paths. */
async function callImport(
  publicId: string,
  action = '',
  request?: Pick<ApiRequest, 'method' | 'json'>,
): Promise<ApiResult<ImportDetail>> {
  if (!/^[a-zA-Z0-9]+$/.test(publicId)) return { ok: false, status: 404 }
  return memberApi(`${IMPORTS}${publicId}/${action}`, request)
}

export const listImports = cache(() => memberApi<ImportSummary[]>(IMPORTS))

export const getImport = cache((publicId: string) => callImport(publicId))

export function uploadStatement(file: File) {
  const form = new FormData()
  form.set('file', file)
  return memberApi<ImportDetail>(IMPORTS, { method: 'POST', form })
}

export const saveReview = (
  publicId: string,
  json: { revision: number; values: StatementValues },
) => callImport(publicId, 'review/', { method: 'PUT', json })

export const confirmImport = (
  publicId: string,
  json: { revision: number; acknowledged_warnings: string[] },
) => callImport(publicId, 'confirm/', { method: 'POST', json })

export const retryImport = (publicId: string) =>
  callImport(publicId, 'retry/', { method: 'POST' })

export const discardImport = (publicId: string) =>
  callImport(publicId, 'discard/', { method: 'POST' })
