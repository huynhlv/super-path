import 'server-only'
import { cache } from 'react'
import { memberApi } from '@/features/auth/server/member-api'
import type { ProjectionInputs, ScenarioResult, StartingPoint } from '../types'

export const getStartingPoint = cache(() =>
  memberApi<StartingPoint>('/member/projections/starting-point/'),
)

export const calculate = (json: ProjectionInputs) =>
  memberApi<{ scenarios: ScenarioResult[] }>('/member/projections/compare/', { method: 'POST', json })
