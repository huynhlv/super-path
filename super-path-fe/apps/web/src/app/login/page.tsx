import type { Metadata } from 'next'
import Link from 'next/link'
import { AuthPage } from '@/features/auth/components/AuthPage'
import { LoginForm } from '@/features/auth/components/LoginForm'
import { getI18n } from '@/lib/i18n-server'

export async function generateMetadata(): Promise<Metadata> {
  const { t } = await getI18n()
  return { title: t('Sign in') }
}

export default async function LoginPage({ searchParams }: PageProps<'/login'>) {
  const { t } = await getI18n()
  const expired = 'expired' in (await searchParams)

  return (
    <AuthPage
      title={t('Sign in to SuperPath')}
      footer={
        <>
          {t('New to SuperPath?')}{' '}
          <Link href="/register" className="text-foreground underline underline-offset-4">
            {t('Create an account')}
          </Link>
        </>
      }
    >
      <LoginForm
        notice={
          expired ? t('Your session has expired. Please sign in again.') : undefined
        }
      />
    </AuthPage>
  )
}
