import vi from '../locales/vi.json'
import type { CentsAmount, IsoDateString } from '../types'

export type Locale = 'en' | 'vi'
export type MessageKey = keyof typeof vi

export const LOCALE_COOKIE = 'superpath_locale'

export const LOCALE_OPTIONS: { value: Locale; label: string }[] = [
  { value: 'en', label: 'English' },
  { value: 'vi', label: 'Tiếng Việt' },
]

export function isLocale(value: unknown): value is Locale {
  return value === 'en' || value === 'vi'
}

/** The user's saved choice, otherwise the first language the browser asks for that we have. */
export function resolveLocale(
  saved: string | undefined,
  acceptLanguage: string | null,
): Locale {
  if (isLocale(saved)) return saved
  for (const entry of (acceptLanguage ?? '').split(',')) {
    const base = entry.trim().toLowerCase().split(/[-;]/)[0]
    if (isLocale(base)) return base
  }
  return 'en'
}

/**
 * Text and number formatting for one locale. A plain value rather than a global,
 * because the server renders requests in different languages at the same time.
 */
export function createI18n(locale: Locale) {
  const tag = locale === 'vi' ? 'vi-VN' : 'en-AU'
  return {
    locale,
    t(key: MessageKey, values: Record<string, string> = {}) {
      const message: string = locale === 'vi' ? vi[key] : key
      return message.replace(/{{(\w+)}}/g, (match, name) => values[name] ?? match)
    },
    formatMoney: (cents: CentsAmount) =>
      new Intl.NumberFormat(tag, { style: 'currency', currency: 'AUD' }).format(
        cents / 100,
      ),
    /** Whole dollars, for estimates. */
    formatDollars: (cents: CentsAmount, options?: Intl.NumberFormatOptions) =>
      new Intl.NumberFormat(tag, {
        style: 'currency',
        currency: 'AUD',
        maximumFractionDigits: 0,
        ...options,
      }).format(cents / 100),
    formatDate: (value: IsoDateString) =>
      new Intl.DateTimeFormat(tag, { dateStyle: 'medium', timeZone: 'UTC' }).format(
        new Date(`${value}T00:00:00Z`),
      ),
    // A fixed zone, so that the server and the browser render the same text.
    formatDateTime: (value: string) =>
      new Intl.DateTimeFormat(tag, {
        dateStyle: 'medium',
        timeStyle: 'short',
        timeZone: 'Australia/Sydney',
      }).format(new Date(value)),
  }
}
