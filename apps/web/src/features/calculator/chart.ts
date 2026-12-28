import type { CentsAmount } from '@/types'
import type { ScenarioResult } from './types'

/** Balances in today's dollars by age, from now until retirement. */
export function toSeries(result: ScenarioResult): Map<number, CentsAmount> {
  const [first] = result.years
  return new Map([
    [first.age - 1, first.opening_balance_cents],
    ...result.years.map((year): [number, CentsAmount] => [
      year.age,
      year.closing_balance_today_cents,
    ]),
  ])
}

/** Round axis values from zero to at least `max`, about four steps apart. */
export function axisTicks(max: number): number[] {
  if (max <= 0) return [0, 1]
  const rough = max / 4
  const power = 10 ** Math.floor(Math.log10(rough))
  const step = ([1, 2, 2.5, 5, 10].find((size) => size * power >= rough) ?? 10) * power
  return Array.from({ length: Math.ceil(max / step) + 1 }, (_, index) => index * step)
}

/** Whole ages from `start` to `end`, at most seven of them. */
export function ageTicks(start: number, end: number): number[] {
  const step = [1, 2, 5, 10].find((size) => (end - start) / size <= 6) ?? 20
  const ticks = []
  for (let age = Math.ceil(start / step) * step; age <= end; age += step) ticks.push(age)
  return ticks
}
