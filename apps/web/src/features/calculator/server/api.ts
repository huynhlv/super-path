import 'server-only'
import { cache } from 'react'
import { memberApi } from '@/features/auth/server/member-api'
import type { ProjectionInputs, ScenarioResult, StartingPoint } from '../types'

const PROJECTIONS = '/member/projections/'

export const getStartingPoint = cache(() => memberApi<StartingPoint>(PROJECTIONS))

export const calculate = (json: ProjectionInputs) =>
  memberApi<{ scenarios: ScenarioResult[] }>(PROJECTIONS, { method: 'POST', json })
