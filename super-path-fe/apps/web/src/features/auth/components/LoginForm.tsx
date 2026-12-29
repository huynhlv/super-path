'use client'

import { useActionState } from 'react'
import { Button, Input, Label, SuAlert } from '@superpath/ui'
import { useI18n } from '@/lib/i18n-client'
import { useLoading } from '@/lib/loading-client'
import { loginAction } from '../actions'

export function LoginForm({ notice }: { notice?: string }) {
  const { t } = useI18n()
  const [state, action, pending] = useActionState(loginAction, {
    error: '',
    username: '',
  })
  useLoading(pending)
  const error = state.error || notice

  return (
    <form className="space-y-4" action={action}>
      {error && <SuAlert tone="error" message={error} />}

      <div className="space-y-1.5">
        <Label htmlFor="username">{t('Username')}</Label>
        <Input
          id="username"
          name="username"
          type="text"
          autoComplete="username"
          autoCapitalize="none"
          required
          defaultValue={state.username}
          className="h-10"
        />
      </div>

      <div className="space-y-1.5">
        <Label htmlFor="password">{t('Password')}</Label>
        <Input
          id="password"
          name="password"
          type="password"
          autoComplete="current-password"
          required
          className="h-10"
          aria-describedby="password-hint"
        />
        <p id="password-hint" className="text-xs text-muted-foreground">
          {t('Forgot your password? Contact an administrator to reset it.')}
        </p>
      </div>

      <Button type="submit" size="lg" className="w-full" disabled={pending}>
        {t('Sign in')}
      </Button>
    </form>
  )
}
