import 'server-only'
import { cache } from 'react'
import type { Me } from '@/lib/api-schema'
import { memberApi } from '@/lib/member-api'

/** What to offer the user. The API checks permissions again on every request. */
export const getMe = cache(() => memberApi<Me>('/me/'))
