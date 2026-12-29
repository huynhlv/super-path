import { listAuditEvents } from '../server/api'
import { AdminError } from './AdminError'
import { AuditTable } from './AuditTable'

export async function AuditList() {
  const result = await listAuditEvents()
  if (!result.ok) return <AdminError status={result.status} />
  return <AuditTable firstPage={result.data} />
}
