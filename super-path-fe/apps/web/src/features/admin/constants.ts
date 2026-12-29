import type { MessageKey } from '@/lib/i18n'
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
