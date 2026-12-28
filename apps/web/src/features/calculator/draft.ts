import { centsToText, textToCents } from '@/lib/money'
import { DEFAULTS } from './constants'
import type { ProjectionInputs, StartingPoint } from './types'

export type MemberField = keyof ProjectionInputs['member']
export type ScenarioField = keyof ProjectionInputs['scenarios'][number]

export interface DraftScenario extends Record<ScenarioField, string> {
  /** Identifies the card while editing. Not sent to the API. */
  id: number
}

/** The form's contents: every value is the text in its input. */
export interface CalculatorDraft {
  member: Record<MemberField, string>
  scenarios: DraftScenario[]
}

export function createDraft(
  start: StartingPoint,
  names: { current: string; extra: string },
): CalculatorDraft {
  const scenario = {
    id: 0,
    name: names.current,
    retirement_age: DEFAULTS.retirement_age,
    employer_rate_percent: start.rules.super_guarantee_percent,
    salary_sacrifice_cents: '0.00',
    investment_return_percent: DEFAULTS.investment_return_percent,
  }
  return {
    member: {
      current_age: '',
      current_balance_cents: centsToText(start.current_balance_cents),
      annual_salary_cents: '',
      annual_costs_cents: centsToText(start.annual_costs_cents),
      salary_growth_percent: DEFAULTS.salary_growth_percent,
      inflation_percent: DEFAULTS.inflation_percent,
    },
    scenarios: [
      scenario,
      {
        ...scenario,
        id: 1,
        name: names.extra,
        salary_sacrifice_cents: DEFAULTS.extra_contribution,
      },
    ],
  }
}

const age = (text: string) => (/^\d{1,3}$/.test(text.trim()) ? Number(text) : null)
const cents = (text: string) => textToCents(text) ?? null
const percent = (text: string) => text.replace(/%\s*$/, '').trim()

export function toInputs({ member, scenarios }: CalculatorDraft): ProjectionInputs {
  return {
    member: {
      current_age: age(member.current_age),
      current_balance_cents: cents(member.current_balance_cents),
      annual_salary_cents: cents(member.annual_salary_cents),
      annual_costs_cents: cents(member.annual_costs_cents),
      salary_growth_percent: percent(member.salary_growth_percent),
      inflation_percent: percent(member.inflation_percent),
    },
    scenarios: scenarios.map((scenario) => ({
      name: scenario.name.trim(),
      retirement_age: age(scenario.retirement_age),
      employer_rate_percent: percent(scenario.employer_rate_percent),
      salary_sacrifice_cents: cents(scenario.salary_sacrifice_cents),
      investment_return_percent: percent(scenario.investment_return_percent),
    })),
  }
}
