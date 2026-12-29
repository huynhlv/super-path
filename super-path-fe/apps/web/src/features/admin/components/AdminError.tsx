import { SuEmptyState } from '@superpath/ui'
import { LoadError } from '@/features/dashboard/components/LoadError'
import { getI18n } from '@/lib/i18n-server'

/** Why an admin section is missing: no permission, or a failure worth retrying. */
export async function AdminError({
  status,
  headingLevel = 'h2',
}: {
  status: number
  headingLevel?: 'h1' | 'h2'
}) {
  const { t } = await getI18n()
  if (status !== 403) return <LoadError message={t('Unable to load this information.')} />
  return (
    <SuEmptyState
      headingLevel={headingLevel}
      title={t('You do not have access to this page')}
      description={t('Ask an administrator if you need it for your work.')}
    />
  )
}
