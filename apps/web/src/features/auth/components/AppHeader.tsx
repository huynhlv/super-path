'use client'

import { useActionState } from 'react'
import { logoutAction } from '../actions'
import { LanguageSelect } from './LanguageSelect'

export function AppHeader() {
  const { t } = useI18n()
  const [state, action, pending] = useActionState(logoutAction, { error: '' })

  return (
    <header className="flex flex-wrap items-center justify-between gap-4 border-b border-border py-4">
      <SuBrandMark size="sm" />
      <div className="flex items-center gap-3">
        <LanguageSelect />
        <form action={action}>
          <Button type="submit" variant="outline" disabled={pending}>
            {t('Sign out')}
          </Button>
        </form>
      </div>
      {state.error && (
        <div className="w-full">
          <SuAlert tone="error" message={state.error} />
        </div>
      )}
    </header>
  )
}
