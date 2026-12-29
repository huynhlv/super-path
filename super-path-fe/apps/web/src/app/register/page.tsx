import type { Metadata } from 'next'
import Link from 'next/link'
import { AuthPage } from '@/features/auth/components/AuthPage'
import { RegisterForm } from '@/features/auth/components/RegisterForm'
import { getI18n } from '@/lib/i18n-server'

export async function generateMetadata(): Promise<Metadata> {
  const { t } = await getI18n()
  return { title: t('Create an account') }
}

export default async function RegisterPage() {
  const { t } = await getI18n()

  return (
    <AuthPage
      title={t('Create your SuperPath account')}
      footer={
        <>
          {t('Already have an account?')}{' '}
          <Link href="/login" className="text-foreground underline underline-offset-4">
            {t('Sign in')}
          </Link>
        </>
      }
    >
      <p className="text-sm text-muted-foreground">
        {t('It is free and needs no email address. This is a demonstration, so do not use real personal details.')}
      </p>
      <RegisterForm />
    </AuthPage>
  )
}
