'use client'

import { useEffect, useRef, useState, useTransition } from 'react'
import type { FormEvent } from 'react'
import { Button, Card, CardContent, SuAlert, SuPageHeader } from '@superpath/ui'
import { useI18n } from '@/lib/i18n-client'
import { useLoading } from '@/lib/loading-client'
import { calculateAction } from '../actions'
import { MAX_SCENARIOS } from '../constants'
import { createDraft, toInputs } from '../draft'
import type { CalculatorDraft, MemberField, ScenarioField } from '../draft'
import type { ScenarioResult, StartingPoint } from '../types'
import { CalculatorField } from './CalculatorField'
import type { CalculatorFieldProps } from './CalculatorField'
import { ProjectionResults } from './ProjectionResults'

interface Problem {
  message: string
  fields: Record<string, string>
}

const NO_PROBLEM: Problem = { message: '', fields: {} }

export function Calculator({ start }: { start: StartingPoint }) {
  const { t, formatDate } = useI18n()
  const [draft, setDraft] = useState<CalculatorDraft>(() =>
    createDraft(start, { current: t('Current plan'), extra: t('Contribute more') }),
  )
  const [problem, setProblem] = useState(NO_PROBLEM)
  // `inputs` is what the results were calculated from.
  const [calculated, setCalculated] = useState<{
    inputs: string
    scenarios: ScenarioResult[]
  } | null>(null)
  const [pending, startTransition] = useTransition()
  useLoading(pending)
  const form = useRef<HTMLFormElement>(null)
  const results = useRef<HTMLElement>(null)

  // Take keyboard and screen reader users to what needs attention.
  useEffect(() => {
    if (problem.message) {
      form.current?.querySelector<HTMLElement>('[aria-invalid=true]')?.focus()
    }
  }, [problem.message])
  useEffect(() => {
    if (calculated) results.current?.focus()
  }, [calculated])

  const inputs = toInputs(draft)

  const submit = (event: FormEvent) => {
    event.preventDefault()
    setProblem(NO_PROBLEM)
    startTransition(async () => {
      const result = await calculateAction(inputs)
      if (result.error !== undefined) {
        setProblem({ message: result.error, fields: result.fieldErrors })
      } else {
        setCalculated({ inputs: JSON.stringify(inputs), scenarios: result.scenarios })
      }
    })
  }

  const edit = (next: CalculatorDraft, path: string) => {
    setDraft(next)
    // Scenario paths depend on position, so adding or removing one drops them all.
    setProblem(({ message, fields }) =>
      path === 'scenarios'
        ? NO_PROBLEM
        : {
            message,
            fields: Object.fromEntries(
              Object.entries(fields).filter(([key]) => key !== path),
            ),
          },
    )
  }

  type FieldOptions = Pick<CalculatorFieldProps, 'label' | 'kind' | 'hint'>

  const memberField = (name: MemberField, options: FieldOptions) => {
    const path = `member.${name}`
    return (
      <CalculatorField
        {...options}
        path={path}
        value={draft.member[name]}
        error={problem.fields[path]}
        onChange={(value) =>
          edit({ ...draft, member: { ...draft.member, [name]: value } }, path)
        }
      />
    )
  }

  const scenarioField = (index: number, name: ScenarioField, options: FieldOptions) => {
    const path = `scenarios.${index}.${name}`
    return (
      <CalculatorField
        {...options}
        path={path}
        value={draft.scenarios[index][name]}
        error={problem.fields[path]}
        onChange={(value) =>
          edit(
            {
              ...draft,
              scenarios: draft.scenarios.map((scenario, position) =>
                position === index ? { ...scenario, [name]: value } : scenario,
              ),
            },
            path,
          )
        }
      />
    )
  }

  const addScenario = () => {
    const last = draft.scenarios[draft.scenarios.length - 1]
    const id = Math.max(...draft.scenarios.map((scenario) => scenario.id)) + 1
    const name = t('Scenario {{number}}', { number: String(draft.scenarios.length + 1) })
    edit({ ...draft, scenarios: [...draft.scenarios, { ...last, id, name }] }, 'scenarios')
  }

  const removeScenario = (id: number) =>
    edit(
      { ...draft, scenarios: draft.scenarios.filter((scenario) => scenario.id !== id) },
      'scenarios',
    )

  return (
    <>
      <form ref={form} noValidate onSubmit={submit} className="space-y-8">
        <section className="space-y-4">
          <SuPageHeader
            as="h2"
            title={t('Your details')}
            description={t('These apply to every scenario.')}
          />
          <Card>
            <CardContent className="grid gap-x-6 gap-y-5 sm:grid-cols-2 lg:grid-cols-3">
              {memberField('current_age', { label: t('Current age'), kind: 'age' })}
              {memberField('annual_salary_cents', {
                label: t('Yearly salary before tax'),
                kind: 'money',
                hint: t('Not including superannuation.'),
              })}
              {memberField('current_balance_cents', {
                label: t('Current superannuation balance'),
                kind: 'money',
                hint: start.balance_date
                  ? t('From your account at {{date}}.', {
                      date: formatDate(start.balance_date),
                    })
                  : undefined,
              })}
              {memberField('annual_costs_cents', {
                label: t('Yearly fees and insurance premiums'),
                kind: 'money',
                hint: start.balance_date
                  ? t('Estimated from your latest statement period.')
                  : undefined,
              })}
              {memberField('salary_growth_percent', {
                label: t('Yearly salary growth'),
                kind: 'percent',
              })}
              {memberField('inflation_percent', {
                label: t('Yearly inflation'),
                kind: 'percent',
                hint: t('Used to show results in today’s dollars.'),
              })}
            </CardContent>
          </Card>
        </section>

        <section className="space-y-4">
          <SuPageHeader
            as="h2"
            title={t('Scenarios')}
            description={t('Change one thing at a time to see what difference it makes.')}
            actions={
              draft.scenarios.length < MAX_SCENARIOS && (
                <Button type="button" variant="outline" onClick={addScenario}>
                  {t('Add scenario')}
                </Button>
              )
            }
          />
          <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
            {draft.scenarios.map((scenario, index) => {
              const number = String(index + 1)
              return (
                <Card
                  key={scenario.id}
                  role="group"
                  aria-label={t('Scenario {{number}}', { number })}
                >
                  <CardContent className="space-y-5">
                    {scenarioField(index, 'name', { label: t('Scenario name') })}
                    {scenarioField(index, 'retirement_age', {
                      label: t('Retirement age'),
                      kind: 'age',
                    })}
                    {scenarioField(index, 'employer_rate_percent', {
                      label: t('Employer contributions'),
                      kind: 'percent',
                      hint: t('Share of your salary. The minimum is {{rate}}%.', {
                        rate: String(Number(start.rules.super_guarantee_percent)),
                      }),
                    })}
                    {scenarioField(index, 'salary_sacrifice_cents', {
                      label: t('Yearly salary sacrifice'),
                      kind: 'money',
                      hint: t('Extra contributions from your salary before tax.'),
                    })}
                    {scenarioField(index, 'investment_return_percent', {
                      label: t('Yearly investment return'),
                      kind: 'percent',
                      hint: t('After investment fees and tax.'),
                    })}
                    {draft.scenarios.length > 1 && (
                      <Button
                        type="button"
                        variant="outline"
                        aria-label={t('Remove scenario {{number}}', { number })}
                        onClick={() => removeScenario(scenario.id)}
                      >
                        {t('Remove')}
                      </Button>
                    )}
                  </CardContent>
                </Card>
              )
            })}
          </div>
        </section>

        {problem.message && <SuAlert tone="error" message={problem.message} />}
        <Button type="submit" size="lg" disabled={pending}>
          {pending ? t('Calculating…') : t('Calculate')}
        </Button>
      </form>

      {calculated && (
        <section
          ref={results}
          tabIndex={-1}
          aria-label={t('Results')}
          className="scroll-mt-4 space-y-4 outline-none"
        >
          <ProjectionResults
            scenarios={calculated.scenarios}
            outdated={calculated.inputs !== JSON.stringify(inputs)}
          />
        </section>
      )}
    </>
  )
}
