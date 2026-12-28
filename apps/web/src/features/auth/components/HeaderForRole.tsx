import { getMe } from '../server/me'
import { AppHeader } from './AppHeader'

/** The header with the links that fit the user's role. */
export async function HeaderForRole() {
  const me = await getMe()
  return <AppHeader me={me.ok ? me.data : undefined} />
}
