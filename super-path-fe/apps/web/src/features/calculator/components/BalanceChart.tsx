'use client'

import { useState } from 'react'
import type { KeyboardEvent, PointerEvent } from 'react'
import { Card, CardContent } from '@superpath/ui'
import { useI18n } from '@/lib/i18n-client'
import type { CentsAmount } from '@/types'
import { ageTicks, axisTicks } from '../chart'
import { SCENARIO_COLORS } from '../constants'

export interface BalanceChartProps {
  names: string[]
  series: Map<number, CentsAmount>[]
  /** Every age in any series, ascending and without gaps. */
  ages: number[]
}

/**
 * Lines are SVG stretched to the plot; text and dots are HTML placed by
 * percentage, so they keep their size on small screens.
 */
export function BalanceChart({ names, series, ages }: BalanceChartProps) {
  const { t, formatDollars } = useI18n()
  const [active, setActive] = useState<number | null>(null)

  const start = ages[0]
  const end = ages[ages.length - 1]
  const ticks = axisTicks(Math.max(...series.flatMap((balances) => [...balances.values()])))
  const top = ticks[ticks.length - 1]
  const x = (age: number) => ((age - start) / (end - start)) * 100
  const y = (cents: number) => 100 - (cents / top) * 100

  const readout = (age: number) =>
    series.flatMap((balances, index) => {
      const cents = balances.get(age)
      return cents === undefined
        ? []
        : [{ index, name: names[index], cents, text: formatDollars(cents) }]
    })

  const follow = (event: PointerEvent<HTMLDivElement>) => {
    const box = event.currentTarget.getBoundingClientRect()
    const share = Math.min(1, Math.max(0, (event.clientX - box.left) / box.width))
    setActive(start + Math.round(share * (end - start)))
  }

  const move = (event: KeyboardEvent) => {
    const from = active ?? end
    const target = {
      ArrowLeft: from - 1,
      ArrowDown: from - 1,
      ArrowRight: from + 1,
      ArrowUp: from + 1,
      Home: start,
      End: end,
    }[event.key]
    if (target === undefined) return
    event.preventDefault()
    setActive(Math.min(end, Math.max(start, target)))
  }

  const current = active ?? end

  return (
    <Card>
      <CardContent className="space-y-4">
        <h3 className="font-medium">{t('Balance by age, in today’s dollars')}</h3>
        <ul className="flex flex-wrap gap-x-5 gap-y-1 text-xs text-muted-foreground">
          {names.map((name, index) => (
            <li key={index} className="flex items-center gap-2 wrap-anywhere">
              <span
                aria-hidden="true"
                className="h-0.5 w-4 shrink-0 rounded-full"
                style={{ background: SCENARIO_COLORS[index] }}
              />
              {name}
            </li>
          ))}
        </ul>

        <div className="pt-2 pr-3 pb-10 pl-14">
          <div
            role="slider"
            tabIndex={0}
            aria-label={t('Age')}
            aria-valuemin={start}
            aria-valuemax={end}
            aria-valuenow={current}
            aria-valuetext={[
              t('Age {{age}}', { age: String(current) }),
              ...readout(current).map(({ name, text }) => `${name}: ${text}`),
            ].join(', ')}
            className="relative h-64 touch-pan-y rounded-sm outline-none focus-visible:ring-3 focus-visible:ring-ring/50"
            onPointerMove={follow}
            onPointerDown={follow}
            onPointerLeave={() => setActive(null)}
            onFocus={(event) => {
              if (event.currentTarget.matches(':focus-visible')) setActive(current)
            }}
            onBlur={() => setActive(null)}
            onKeyDown={move}
          >
            {ticks.map((tick) => (
              <div
                key={tick}
                aria-hidden="true"
                className="absolute inset-x-0 border-t border-border"
                style={{ top: `${y(tick)}%` }}
              >
                <span className="absolute right-full mr-2 -translate-y-1/2 text-xs whitespace-nowrap text-muted-foreground tabular-nums">
                  {formatDollars(tick, { notation: 'compact', maximumFractionDigits: 1 })}
                </span>
              </div>
            ))}
            {ageTicks(start, end).map((age) => (
              <span
                key={age}
                aria-hidden="true"
                className="absolute top-full mt-2 -translate-x-1/2 text-xs text-muted-foreground tabular-nums"
                style={{ left: `${x(age)}%` }}
              >
                {age}
              </span>
            ))}
            <span
              aria-hidden="true"
              className="absolute top-full left-1/2 mt-6 -translate-x-1/2 text-xs text-muted-foreground"
            >
              {t('Age')}
            </span>

            {active !== null && (
              <div
                className="absolute inset-y-0 border-l border-muted-foreground"
                style={{ left: `${x(active)}%` }}
              />
            )}
            <svg
              aria-hidden="true"
              viewBox="0 0 100 100"
              preserveAspectRatio="none"
              className="absolute inset-0 size-full overflow-visible"
            >
              {series.map((balances, index) => (
                <polyline
                  key={index}
                  points={[...balances].map(([age, cents]) => `${x(age)},${y(cents)}`).join(' ')}
                  fill="none"
                  stroke={SCENARIO_COLORS[index]}
                  strokeWidth={2}
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  vectorEffect="non-scaling-stroke"
                />
              ))}
            </svg>
            {series.map((balances, index) => {
              const age = active ?? Math.max(...balances.keys())
              const cents = balances.get(age)
              return (
                cents !== undefined && (
                  <span
                    key={index}
                    aria-hidden="true"
                    className="absolute size-2.5 -translate-1/2 rounded-full ring-2 ring-card"
                    style={{
                      left: `${x(age)}%`,
                      top: `${y(cents)}%`,
                      background: SCENARIO_COLORS[index],
                    }}
                  />
                )
              )
            })}

            {active !== null && (
              <div
                aria-hidden="true"
                className="pointer-events-none absolute top-0 z-10 w-max max-w-52 space-y-1 rounded-lg border border-border bg-popover px-3 py-2 text-xs text-popover-foreground shadow-md"
                style={
                  x(active) > 50
                    ? { right: `calc(${100 - x(active)}% + 0.75rem)` }
                    : { left: `calc(${x(active)}% + 0.75rem)` }
                }
              >
                <p className="text-muted-foreground">
                  {t('Age {{age}}', { age: String(active) })}
                </p>
                {readout(active).map(({ index, name, text }) => (
                  <p key={index} className="flex items-center gap-2">
                    <span
                      className="h-0.5 w-3 shrink-0 rounded-full"
                      style={{ background: SCENARIO_COLORS[index] }}
                    />
                    <strong className="font-semibold tabular-nums">{text}</strong>
                    <span className="truncate text-muted-foreground">{name}</span>
                  </p>
                ))}
              </div>
            )}
          </div>
        </div>
      </CardContent>
    </Card>
  )
}
