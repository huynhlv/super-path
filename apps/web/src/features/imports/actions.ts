'use server'

import { refresh } from 'next/cache'
import { redirect } from 'next/navigation'
import type { ApiResult } from '@/features/auth/server/member-api'
import {
  confirmImport,
  discardImport,
  retryImport,
  saveReview,
  uploadStatement,
} from './server/api'
import type { ImportDetail, StatementValues } from './types'

export type ImportActionResult =
  | { item: ImportDetail; error?: undefined }
  | { error: string }

/** What the form shows: the updated import, or a message for the member. */
async function describe(
  request: Promise<ApiResult<ImportDetail>>,
): Promise<ImportActionResult> {
  const [{ t }, result] = await Promise.all([getI18n(), request])
  if (result.ok) return { item: result.data }
  if (result.status === 0) {
    return { error: t('Unable to reach SuperPath. Please try again.') }
  }
  return { error: result.detail ?? t('Something went wrong. Please try again.') }
}

export async function uploadAction(
  _previous: { error: string },
  formData: FormData,
): Promise<{ error: string }> {
  const { t } = await getI18n()
  const file = formData.get('file')
  if (!(file instanceof File) || !file.size) return { error: t('Choose a PDF file.') }
  const result = await describe(uploadStatement(file))
  if (result.error !== undefined) return { error: result.error }
  redirect(`/imports/${result.item.public_id}`)
}

export async function saveReviewAction(
  publicId: string,
  revision: number,
  values: StatementValues,
): Promise<ImportActionResult> {
  const result = await describe(saveReview(publicId, { revision, values }))
  // Also updates the history below the form.
  if (result.error === undefined) refresh()
  return result
}

export async function confirmAction(
  publicId: string,
  revision: number,
  acknowledgedWarnings: string[],
): Promise<ImportActionResult> {
  const result = await describe(
    confirmImport(publicId, {
      revision,
      acknowledged_warnings: acknowledgedWarnings,
    }),
  )
  if (result.error === undefined) refresh()
  return result
}

export async function retryAction(publicId: string): Promise<{ error: string }> {
  const result = await describe(retryImport(publicId))
  if (result.error !== undefined) return { error: result.error }
  refresh()
  return { error: '' }
}

export async function discardAction(publicId: string): Promise<{ error: string }> {
  const result = await describe(discardImport(publicId))
  if (result.error !== undefined) return { error: result.error }
  redirect('/imports')
}
