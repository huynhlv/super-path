import { redirect } from 'next/navigation'
import { getAccessToken } from '@/features/auth/server/access'
import { LoadError } from '@/features/dashboard/components/LoadError'
import { ImportList } from '@/features/imports/components/ImportList'
import { UploadForm } from '@/features/imports/components/UploadForm'
import { listImports } from '@/features/imports/server/api'

export default async function ImportsPage() {
  const { t, locale } = await getI18n()
  const accessToken = await getAccessToken()
  const result = accessToken ? await listImports(accessToken, locale) : null

  if (result && !result.ok && result.status === 401) redirect('/login?expired')
  return (
    <>
      <SuPageHeader
        eyebrow={t('Statements')}
        title={t('Import a statement')}
        description={t(
          'Upload a superannuation statement, check what was read from it, then add it to your account.',
        )}
      />
      {result?.ok ? (
        <>
          <UploadForm />
          <ImportList imports={result.data} />
        </>
      ) : (
        <LoadError
          message={result?.error?.detail ?? t('Unable to load your statements.')}
        />
      )}
    </>
  )
}
