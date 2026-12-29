import { useI18n } from '@/lib/i18n-client'
import type { ImportIssue } from '../types'

export const notesId = (path: string) => `${path}-notes`

/** Accessibility attributes that tie an input to its `FieldNotes`. */
export const describedBy = (path: string, issues: ImportIssue[]) => ({
  'aria-describedby': notesId(path),
  'aria-invalid': issues.some((issue) => issue.severity === 'error'),
})

/** What is wrong with one input. Colour is never the only sign of severity. */
export function FieldNotes({ path, issues }: { path: string; issues: ImportIssue[] }) {
  const { t } = useI18n()
  return (
    <div id={notesId(path)} className="space-y-0.5 text-xs">
      {issues.map((issue) => (
        <p
          key={issue.key}
          className={
            issue.severity === 'error'
              ? 'text-destructive'
              : 'text-amber-800 dark:text-amber-200'
          }
        >
          <strong className="font-medium">
            {issue.severity === 'error' ? t('Error') : t('Warning')}:
          </strong>{' '}
          {issue.message}
        </p>
      ))}
    </div>
  )
}
