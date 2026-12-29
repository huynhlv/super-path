'use client'

import { Card, CardContent, SuAlert, SuDataTable, SuPageHeader } from '@superpath/ui'
import type { SuDataTableColumn } from '@superpath/ui'
import type { MessageKey } from '@/lib/i18n'
import { useI18n } from '@/lib/i18n-client'
import { SCENARIO_COLORS } from '../constants'
import { toSeries } from '../chart'
import type { ScenarioResult } from '../types'
import { BalanceChart } from './BalanceChart'

interface Row {
  label: MessageKey
  value: (scenario: ScenarioResult) => string
}

export function ProjectionResults({
  scenarios,
  outdated,
}: {
  scenarios: ScenarioResult[]
  outdated: boolean
}) {
  const { t, formatDollars } = useI18n()
  const [first] = scenarios
  const difference = (cents: number) =>
    formatDollars(cents, { signDisplay: 'exceptZero' })

  const compare = (scenario: ScenarioResult) => {
    const cents = scenario.difference_today_cents
    const values = { amount: formatDollars(Math.abs(cents)), name: first.name }
    if (cents > 0) return t('{{amount}} more than {{name}}', values)
    if (cents < 0) return t('{{amount}} less than {{name}}', values)
    return t('Same as {{name}}', values)
  }

  const rows: Row[] = [
    { label: 'Retirement age', value: (s) => String(s.retirement_age) },
    {
      label: 'Balance at retirement, in today’s dollars',
      value: (s) => formatDollars(s.final_balance_today_cents),
    },
    {
      label: 'Difference from the first scenario',
      value: (s) => (s === first ? '–' : difference(s.difference_today_cents)),
    },
    {
      label: 'Balance at retirement, in future dollars',
      value: (s) => formatDollars(s.final_balance_cents),
    },
    {
      label: 'Starting balance',
      value: (s) => formatDollars(s.years[0].opening_balance_cents),
    },
    {
      label: 'Employer contributions',
      value: (s) => difference(s.totals.employer_contributions_cents),
    },
    {
      label: 'Salary sacrifice',
      value: (s) => difference(s.totals.salary_sacrifice_cents),
    },
    {
      label: 'Contributions tax',
      value: (s) => difference(s.totals.contributions_tax_cents),
    },
    {
      label: 'Fees and insurance premiums',
      value: (s) => difference(s.totals.costs_cents),
    },
    {
      label: 'Investment earnings',
      value: (s) => difference(s.totals.investment_earnings_cents),
    },
  ]

  const series = scenarios.map(toSeries)
  const ages = [...new Set(series.flatMap((balances) => [...balances.keys()]))].sort(
    (a, b) => a - b,
  )
  const scenarioColumns = <T,>(
    render: (index: number, row: T) => string,
  ): SuDataTableColumn<T>[] =>
    scenarios.map((scenario, index) => ({
      id: String(index),
      header: scenario.name,
      align: 'right',
      headerClassName: 'normal-case',
      cellClassName: 'tabular-nums',
      render: (row) => render(index, row),
    }))

  return (
    <>
      <SuPageHeader
        as="h2"
        title={t('Results')}
        description={t('Estimated balance at retirement, in today’s dollars.')}
      />
      {outdated && (
        <SuAlert
          tone="warning"
          message={t('You have changed the inputs. Calculate again to update these results.')}
        />
      )}

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
        {scenarios.map((scenario, index) => (
          <Card key={index}>
            <CardContent className="space-y-1">
              <h3 className="flex items-center gap-2 font-medium wrap-anywhere">
                <span
                  aria-hidden="true"
                  className="h-0.5 w-4 shrink-0 rounded-full"
                  style={{ background: SCENARIO_COLORS[index] }}
                />
                {scenario.name}
              </h3>
              <p className="text-2xl font-semibold tracking-tight tabular-nums">
                {formatDollars(scenario.final_balance_today_cents)}
              </p>
              <p className="text-muted-foreground wrap-anywhere">
                {t('At age {{age}}', { age: String(scenario.retirement_age) })}
                {scenario !== first && ` · ${compare(scenario)}`}
              </p>
              {scenario.warnings.map((warning) => (
                <p
                  key={warning.code}
                  className="pt-1 text-xs text-amber-800 dark:text-amber-200"
                >
                  <strong className="font-medium">{t('Warning')}:</strong> {warning.message}
                </p>
              ))}
            </CardContent>
          </Card>
        ))}
      </div>

      <BalanceChart names={scenarios.map(({ name }) => name)} series={series} ages={ages} />

      <h3 className="pt-2 font-medium">{t('How the scenarios compare')}</h3>
      <SuDataTable
        caption={t('How the scenarios compare')}
        columns={[
          {
            id: 'label',
            header: t('Detail'),
            cellClassName: 'whitespace-normal min-w-40',
            render: (row: Row) => t(row.label),
          },
          ...scenarioColumns<Row>((index, row) => row.value(scenarios[index])),
        ]}
        data={rows}
        getRowKey={(row) => row.label}
        emptyTitle=""
      />
      <p className="text-xs text-muted-foreground">
        {t(
          'From the starting balance down, amounts are totals in future dollars and add up to the balance in future dollars, apart from rounding to whole dollars.',
        )}
      </p>

      <details className="space-y-3">
        <summary className="cursor-pointer text-sm font-medium">
          {t('Balance at each age, in today’s dollars')}
        </summary>
        <SuDataTable
          caption={t('Balance at each age, in today’s dollars')}
          columns={[
            { id: 'age', header: t('Age'), render: (age: number) => String(age) },
            ...scenarioColumns<number>((index, age) => {
              const cents = series[index].get(age)
              return cents === undefined ? '–' : formatDollars(cents)
            }),
          ]}
          data={ages}
          getRowKey={String}
          emptyTitle=""
        />
      </details>
    </>
  )
}
