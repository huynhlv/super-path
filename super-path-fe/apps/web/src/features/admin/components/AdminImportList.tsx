import { listAllImports } from '../server/api'
import type { ImportView } from '../types'
import { AdminError } from './AdminError'
import { AdminImportTable } from './AdminImportTable'

export async function AdminImportList({ view }: { view: ImportView }) {
  const result = await listAllImports(view)
  if (!result.ok) return <AdminError status={result.status} />
  return <AdminImportTable view={view} firstPage={result.data} />
}
