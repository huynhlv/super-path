import { SuEmptyState } from '@superpath/ui'
import { LoadError } from '@/features/dashboard/components/LoadError'
import { getI18n } from '@/lib/i18n-server'
import { getStartingPoint } from '../server/api'
import { Assumptions } from './Assumptions'
import { Calculator } from './Calculator'

export async function CalculatorSection() {
  const { t } = await getI18n()
  const result = await getStartingPoint()

  if (result.ok) {
    return (
      <>
        <Calculator start={result.data} />
        <Assumptions rules={result.data.rules} />
      </>
    )
  }
  if (result.status !== 404) {
    return <LoadError message={t('Unable to load the calculator.')} />
  }
  return (
    <SuEmptyState
      headingLevel="h2"
      title={t('No account found')}
      description={t('There is no synthetic member account associated with this session.')}
    />
  )
}
