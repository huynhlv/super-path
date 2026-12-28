import type { CentsAmount, IsoDateString } from '@/types'

/** A decimal as text, such as "12.00", so that it is never rounded. */
export type Percent = string

export interface CalculatorRules {
  financial_year: string
  super_guarantee_percent: Percent
  contributions_tax_percent: Percent
  concessional_cap_cents: CentsAmount
  preservation_age: number
}

/** Inputs the API suggests from the member's account. */
export interface StartingPoint {
  current_balance_cents: CentsAmount
  balance_date: IsoDateString
  annual_costs_cents: CentsAmount
  rules: CalculatorRules
}

/** Null means missing or unreadable. The API answers with what it accepts. */
export interface ProjectionInputs {
  member: {
    current_age: number | null
    current_balance_cents: CentsAmount | null
    annual_salary_cents: CentsAmount | null
    annual_costs_cents: CentsAmount | null
    salary_growth_percent: Percent
    inflation_percent: Percent
  }
  scenarios: {
    name: string
    retirement_age: number | null
    employer_rate_percent: Percent
    salary_sacrifice_cents: CentsAmount | null
    investment_return_percent: Percent
  }[]
}

/** Signed by their effect on the balance, so tax and costs are negative. */
export interface ProjectionTotals {
  employer_contributions_cents: CentsAmount
  salary_sacrifice_cents: CentsAmount
  contributions_tax_cents: CentsAmount
  costs_cents: CentsAmount
  investment_earnings_cents: CentsAmount
}

export interface ProjectionYear extends ProjectionTotals {
  age: number
  opening_balance_cents: CentsAmount
  closing_balance_cents: CentsAmount
  closing_balance_today_cents: CentsAmount
}

export interface ScenarioResult {
  name: string
  retirement_age: number
  final_balance_cents: CentsAmount
  final_balance_today_cents: CentsAmount
  /** Compared with the first scenario. */
  difference_today_cents: CentsAmount
  totals: ProjectionTotals
  warnings: { code: string; message: string }[]
  years: ProjectionYear[]
}
