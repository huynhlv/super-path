import { expect, test } from 'vitest'
import { readPage, readView } from './constants'

test('unknown query values fall back to the first page of everything', () => {
  expect(readView('failed')).toBe('failed')
  for (const value of [undefined, 'x', ['failed', 'all'], '']) {
    expect(readView(value)).toBe('all')
  }
  expect(readPage('12')).toBe(12)
  for (const value of [undefined, '0', '-1', '1.5', '2&view=x', ['2'], '9999999']) {
    expect(readPage(value)).toBe(1)
  }
})
