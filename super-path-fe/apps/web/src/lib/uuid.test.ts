import { expect, test } from 'vitest'
import { isUuid, shortUuid } from './uuid'

const ID = '6edf0783-5063-4c47-8486-ddb11c2b68bf'

test('only a whole UUID may become part of an API path', () => {
  expect(isUuid(ID)).toBe(true)
  for (const value of ['', '42', 'overview', '../me', `${ID}/confirm`, `${ID}\n`, `x${ID}`]) {
    expect(isUuid(value)).toBe(false)
  }
  expect(shortUuid(ID)).toBe('6edf0783')
})
