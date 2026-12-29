'use server'

import { getI18n } from '@/lib/i18n-server'
import { calculate } from './server/api'
import type { ProjectionInputs, ScenarioResult } from './types'

export type CalculateResult =
  | { scenarios: ScenarioResult[]; error?: undefined }
  | { error: string; fieldErrors: Record<string, string> }

export async function calculateAction(inputs: ProjectionInputs): Promise<CalculateResult> {
  const [{ t }, result] = await Promise.all([getI18n(), calculate(inputs)])
  if (result.ok) return { scenarios: result.data.scenarios }
  const { status, detail, fieldErrors = {} } = result
  if (Object.keys(fieldErrors).length) {
    return { error: t('Check the highlighted values and try again.'), fieldErrors }
  }
  return {
    error:
      status === 0
        ? t('Unable to reach SuperPath. Please try again.')
        : (detail ?? t('Something went wrong. Please try again.')),
    fieldErrors,
  }
}
