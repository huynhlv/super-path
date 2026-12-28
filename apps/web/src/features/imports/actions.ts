'use server'

import { refresh } from 'next/cache'
import { redirect } from 'next/navigation'
import { getAccessToken } from '@/features/auth/server/access'
import {
  confirmImport,
  discardImport,
  retryImport,
  saveReview,
  uploadStatement,
} from './server/api'
import type { ApiResult } from './server/api'
import type { ImportDetail, StatementValues } from './types'

export type ImportActionResult =
  | { item: ImportDetail; error?: undefined }
  | { error: string }

/** Run one API call for the signed-in member and describe any failure. */
async function run(
  request: (accessToken: string, locale: Locale) => Promise<ApiResult<ImportDetail>>,
): Promise<ImportActionResult> {
  const { t, locale } = await getI18n()
  const accessToken = await getAccessToken()
  const result: ApiResult<ImportDetail> = accessToken
    ? await request(accessToken, locale)
    : { ok: false, status: 0 }
  if (result.ok) return { item: result.data }
  if (result.status === 401) redirect('/login?expired')
  if (result.status === 0) {
    return { error: t('Unable to reach SuperPath. Please try again.') }
  }
  return {
    error: result.error?.detail ?? t('Something went wrong. Please try again.'),
  }
}

export async function uploadAction(
  _previous: { error: string },
  formData: FormData,
): Promise<{ error: string }> {
  const { t } = await getI18n()
  const file = formData.get('file')
  if (!(file instanceof File) || !file.size) return { error: t('Choose a PDF file.') }
  const result = await run((token, locale) => uploadStatement(token, locale, file))
  if (result.error !== undefined) return { error: result.error }
  redirect(`/imports/${result.item.public_id}`)
}

export async function saveReviewAction(
  publicId: string,
  revision: number,
  values: StatementValues,
): Promise<ImportActionResult> {
  const result = await run((token, locale) =>
    saveReview(token, locale, publicId, { revision, values }),
  )
  // Also updates the history below the form.
  if (result.error === undefined) refresh()
  return result
}

export async function confirmAction(
  publicId: string,
  revision: number,
  acknowledgedWarnings: string[],
): Promise<ImportActionResult> {
  const result = await run((token, locale) =>
    confirmImport(token, locale, publicId, {
      revision,
      acknowledged_warnings: acknowledgedWarnings,
    }),
  )
  if (result.error === undefined) refresh()
  return result
}

export async function retryAction(publicId: string): Promise<{ error: string }> {
  const result = await run((token, locale) => retryImport(token, locale, publicId))
  if (result.error !== undefined) return { error: result.error }
  refresh()
  return { error: '' }
}

export async function discardAction(publicId: string): Promise<{ error: string }> {
  const result = await run((token, locale) => discardImport(token, locale, publicId))
  if (result.error !== undefined) return { error: result.error }
  redirect('/imports')
}
