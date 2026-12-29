import { expect, test } from 'vitest'
import { readView } from './constants'

test('unknown query values fall back to everything', () => {
  expect(readView('failed')).toBe('failed')
  for (const value of [undefined, 'x', ['failed', 'all'], '']) {
    expect(readView(value)).toBe('all')
  }
})
