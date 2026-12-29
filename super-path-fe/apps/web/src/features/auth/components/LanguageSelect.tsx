'use client'

import { useTransition } from 'react'
import {
  Label,
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@superpath/ui'
import { LOCALE_OPTIONS } from '@/lib/i18n'
import { useI18n } from '@/lib/i18n-client'
import { useLoading } from '@/lib/loading-client'
import { setLocaleAction } from '../actions'

export function LanguageSelect() {
  const { locale, t } = useI18n()
  const [pending, startTransition] = useTransition()
  useLoading(pending)

  return (
    <div className="flex items-center gap-2">
      <Label htmlFor="language-select" className="font-normal text-muted-foreground">
        {t('Language')}
      </Label>
      <Select
        value={locale}
        items={LOCALE_OPTIONS}
        disabled={pending}
        onValueChange={(value) => {
          if (value) startTransition(() => setLocaleAction(value))
        }}
      >
        <SelectTrigger
          id="language-select"
          size="sm"
          aria-label={t('Language')}
          className="min-w-28"
        >
          <SelectValue />
        </SelectTrigger>
        <SelectContent align="end">
          {LOCALE_OPTIONS.map((option) => (
            <SelectItem key={option.value} value={option.value}>
              {option.label}
            </SelectItem>
          ))}
        </SelectContent>
      </Select>
    </div>
  )
}
