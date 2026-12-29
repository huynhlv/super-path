import type { CentsAmount } from '@/types'

export function centsToText(cents: CentsAmount | null): string {
  if (cents === null) return ''
  const digits = String(Math.abs(cents)).padStart(3, '0')
  return `${cents < 0 ? '-' : ''}${digits.slice(0, -2)}.${digits.slice(-2)}`
}

/** Integer cents without floating-point arithmetic. Undefined when not an amount. */
export function textToCents(text: string): CentsAmount | null | undefined {
  const value = text.trim()
  if (!value) return null
  const match = value.match(/^(-?)\$?(-?)(\d{1,3}(?:,\d{3})+|\d{1,12})(?:\.(\d{1,2}))?$/)
  if (!match || (match[1] && match[2])) return undefined
  const cents = Number(match[3].replaceAll(',', '') + (match[4] ?? '').padEnd(2, '0'))
  if (!Number.isSafeInteger(cents)) return undefined
  return cents && (match[1] || match[2]) ? -cents : cents
}
