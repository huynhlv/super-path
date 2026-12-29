import type { Member, Scenario } from '@/lib/api-schema'

export type { ScenarioResult, StartingPoint } from '@/lib/api-schema'

/** Null means missing or unreadable. The API answers with what it accepts. */
type Unchecked<T> = { [K in keyof T]: T[K] extends number ? number | null : T[K] }

export interface ProjectionInputs {
  member: Unchecked<Member>
  scenarios: Unchecked<Scenario>[]
}
