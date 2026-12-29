import 'server-only'
import { cache } from 'react'
import { memberApi } from '@/lib/member-api'

/** What to offer the user. The API checks permissions again on every request. */
export interface Me {
  has_member_account: boolean
  can_monitor_imports: boolean
  can_view_import_audit: boolean
}

export const getMe = cache(() => memberApi<Me>('/me/'))
