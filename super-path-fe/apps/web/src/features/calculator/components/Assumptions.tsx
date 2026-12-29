import { Card, CardContent, SuPageHeader } from '@superpath/ui'
import { getI18n } from '@/lib/i18n-server'
import type { CalculatorRules } from '../types'

export async function Assumptions({ rules }: { rules: CalculatorRules }) {
  const { t, formatDollars } = await getI18n()
  const tax = String(Number(rules.contributions_tax_percent))

  const steps = [
    t('Contributions = salary × employer rate + salary sacrifice'),
    t('Contributions tax = contributions × {{tax}}%', { tax }),
    t('Net flow = contributions − contributions tax − fees and insurance premiums'),
    t('Investment earnings = (opening balance + half of the net flow) × investment return'),
    t('Closing balance = opening balance + net flow + investment earnings'),
  ]
  const assumptions = [
    t('Half of the net flow earns a return, because contributions and costs are spread over the year.'),
    t('Your salary and salary sacrifice grow with salary growth each year. Fees and insurance premiums grow with inflation.'),
    t('The investment return is the same every year. Real returns go up and down, and can be negative.'),
    t('Today’s dollars = future balance ÷ (1 + inflation) for each year until retirement. This shows what the balance could buy at today’s prices.'),
    t('Each yearly amount is rounded to the nearest cent, with half a cent rounded up. Results are shown in whole dollars.'),
    t('Rates and limits are those for {{year}}, including the {{cap}} concessional cap on before-tax contributions. Only the first year is checked against the cap.', {
      year: rules.financial_year,
      cap: formatDollars(rules.concessional_cap_cents),
    }),
    t('Not included: the Age Pension, after-tax contributions, extra tax for high incomes or for going over the cap, career breaks, and withdrawals.'),
  ]

  return (
    <section className="space-y-4">
      <SuPageHeader as="h2" title={t('How this is calculated')} />
      <Card>
        <CardContent className="space-y-6">
          <div className="space-y-2">
            <h3 className="font-medium">{t('For each year until retirement')}</h3>
            <ol className="list-decimal space-y-1 pl-5">
              {steps.map((step) => (
                <li key={step}>{step}</li>
              ))}
            </ol>
          </div>
          <div className="space-y-2">
            <h3 className="font-medium">{t('Assumptions')}</h3>
            <ul className="list-disc space-y-1 pl-5 text-muted-foreground">
              {assumptions.map((assumption) => (
                <li key={assumption}>{assumption}</li>
              ))}
            </ul>
          </div>
        </CardContent>
      </Card>
    </section>
  )
}
