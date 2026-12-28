import { describe, expect, it } from 'vitest'
import { centsToText, textToCents } from './money'

describe('amounts', () => {
  it('reads what members are likely to type', () => {
    const cases: [string, number | null | undefined][] = [
      ['1234.56', 123456],
      ['$1,234.5', 123450],
      ['-$185', -18500],
      ['$-185.00', -18500],
      ['1.15', 115],
      ['-0', 0],
      ['  ', null],
      ['1.234,50', undefined],
      ['1,23', undefined],
      ['--5', undefined],
      ['-$-5', undefined],
      ['12abc', undefined],
      ['1.005', undefined],
    ]
    for (const [text, cents] of cases) expect(textToCents(text), text).toBe(cents)
  })

  it('writes cents exactly', () => {
    expect([0, 5, -29, 12875000].map(centsToText)).toEqual([
      '0.00', '0.05', '-0.29', '128750.00',
    ])
  })
})
