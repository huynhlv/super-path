import Link from 'next/link'
import { SuEmptyState } from '@superpath/ui'
import { getI18n } from '@/lib/i18n-server'

export default async function NotFound() {
  const { t } = await getI18n()
  return (
    <SuEmptyState
      headingLevel="h1"
      title={t('Page not found')}
      action={
        <Link href="/imports" className="text-sm underline underline-offset-4">
          {t('Back to statements')}
        </Link>
      }
    />
  )
}
