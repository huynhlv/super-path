import type { ImportView } from './types'

export const VIEWS: { value: ImportView; label: MessageKey }[] = [
  { value: 'all', label: 'All' },
  { value: 'failed', label: 'Failed' },
  { value: 'incomplete', label: 'Incomplete' },
  { value: 'confirmed', label: 'Confirmed' },
  { value: 'discarded', label: 'Discarded' },
]

type Query = string | string[] | undefined

/** Query values come from the address bar, so anything unknown is ignored. */
export const readView = (value: Query): ImportView =>
  VIEWS.find((view) => view.value === value)?.value ?? 'all'

export const readPage = (value: Query): number =>
  typeof value === 'string' && /^[1-9]\d{0,5}$/.test(value) ? Number(value) : 1
