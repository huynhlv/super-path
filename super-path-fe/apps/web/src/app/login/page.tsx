import type { Metadata } from 'next'
import { Card, CardContent, CardHeader, CardTitle, SuBrandMark } from '@superpath/ui'
import { LanguageSelect } from '@/features/auth/components/LanguageSelect'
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
    <main className="flex min-h-screen items-center justify-center bg-background p-6">
      <div className="w-full max-w-md space-y-6">
        <div className="flex items-center justify-between gap-4">
          <SuBrandMark />
          <LanguageSelect />
        </div>

        <Card className="p-6">
          <CardHeader className="px-0 pt-0">
            <CardTitle className="text-xl font-semibold tracking-tight">
              {t('Sign in to SuperPath')}
            </CardTitle>
          </CardHeader>
          <CardContent className="px-0 pb-0">
            <LoginForm
              notice={
                expired
                  ? t('Your session has expired. Please sign in again.')
                  : undefined
              }
            />
          </CardContent>
        </Card>
      </div>
    </main>
  )
}
