import { expect, test } from 'vitest'
import { withQuery } from './paging'

test('cursors reach the API unchanged, and cannot add other values', () => {
  for (const cursor of ['a+/b==', '2&view=x', '../x']) {
    const url = new URL(withQuery('/admin/', { view: 'all', cursor }), 'http://x')
    expect(url.pathname).toBe('/admin/')
    expect(Object.fromEntries(url.searchParams)).toEqual({ view: 'all', cursor })
  }
  expect(withQuery('/', { category: '', cursor: undefined })).toBe('/')
})
