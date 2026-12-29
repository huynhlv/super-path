'use client'

import { useActionState, useEffect, useRef } from 'react'
import type { ComponentProps } from 'react'
import { Button, Input, Label, SuAlert } from '@superpath/ui'
import { useI18n } from '@/lib/i18n-client'
import { useLoading } from '@/lib/loading-client'
import { registerAction } from '../actions'

interface FieldProps extends ComponentProps<typeof Input> {
  name: string
  label: string
  hint?: string
  error?: string
}

function Field({ name, label, hint, error, ...input }: FieldProps) {
  return (
    <div className="space-y-1.5">
      <Label htmlFor={name}>{label}</Label>
      <Input
        id={name}
        name={name}
        required
        className="h-10"
        aria-invalid={!!error}
        aria-describedby={`${name}-notes`}
        {...input}
      />
      <div id={`${name}-notes`} className="space-y-0.5 text-xs">
        {error && <p className="text-destructive">{error}</p>}
        {hint && <p className="text-muted-foreground">{hint}</p>}
      </div>
    </div>
  )
}

export function RegisterForm() {
  const { t } = useI18n()
  const form = useRef<HTMLFormElement>(null)
  const [state, action, pending] = useActionState(registerAction, { username: '' })
  useLoading(pending)

  // Take the member to the first value to correct.
  useEffect(() => {
    if (state.fieldErrors) {
      form.current?.querySelector<HTMLElement>('[aria-invalid=true]')?.focus()
    }
  }, [state])

  return (
    <form ref={form} className="space-y-4" action={action}>
      {state.error && <SuAlert tone="error" message={state.error} />}
      <Field
        name="username"
        label={t('Username')}
        hint={t('Unaccented letters, numbers and @ . + - _')}
        error={state.fieldErrors?.username}
        autoComplete="username"
        autoCapitalize="none"
        spellCheck={false}
        maxLength={150}
        defaultValue={state.username}
      />
      <Field
        name="password"
        label={t('Password')}
        type="password"
        hint={t('At least 8 characters, and not only numbers.')}
        error={state.fieldErrors?.password}
        autoComplete="new-password"
        maxLength={128}
      />
      <Field
        name="confirm_password"
        label={t('Confirm password')}
        type="password"
        hint={t('If you forget it, contact an administrator to reset it.')}
        error={state.fieldErrors?.confirm_password}
        autoComplete="new-password"
        maxLength={128}
      />
      <Button type="submit" size="lg" className="w-full" disabled={pending}>
        {t('Create account')}
      </Button>
    </form>
  )
}
