import { expect, test, vi } from 'vitest'
import { createLoading, pageUrl } from './loading'

test('stays active until every request has finished', () => {
  const loading = createLoading()
  const hideFirst = loading.show()
  const hideSecond = loading.show()

  hideFirst()
  hideFirst()
  expect(loading.isActive()).toBe(true)
  hideSecond()
  expect(loading.isActive()).toBe(false)
})

test('is active from the start of a navigation until the page changes', () => {
  const loading = createLoading()
  loading.navigationEnded('/')
  loading.navigationStarted('/imports')
  expect(loading.isActive()).toBe(true)
  loading.navigationEnded('/imports')
  expect(loading.isActive()).toBe(false)
})

test('returning to the current page ends the navigation', () => {
  const loading = createLoading()
  loading.navigationEnded('/')
  loading.navigationStarted('/imports')
  loading.navigationStarted('/')
  expect(loading.isActive()).toBe(false)
})

test('subscribers hear changes until they leave', () => {
  const loading = createLoading()
  const listener = vi.fn()
  const leave = loading.subscribe(listener)
  const hide = loading.show()
  leave()
  hide()
  expect(listener).toHaveBeenCalledTimes(1)
})

test('an address has one spelling', () => {
  expect(pageUrl('/', new URLSearchParams(''))).toBe('/')
  expect(pageUrl('/', new URLSearchParams('?q=a%20b'))).toBe('/?q=a+b')
})
