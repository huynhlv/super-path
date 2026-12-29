'use client'

import { useState, useTransition } from 'react'
import {
  Badge,
  Button,
  Card,
  CardContent,
  Input,
  Label,
  SuAlert,
  SuPageHeader,
} from '@superpath/ui'
import type { MessageKey } from '@/lib/i18n'
import { useI18n } from '@/lib/i18n-client'
import { useLoading } from '@/lib/loading-client'
import { confirmAction, saveReviewAction } from '../actions'
import { STATEMENT_FIELDS } from '../constants'
import { fromDraft, toDraft } from '../draft'
import type { ReviewDraft } from '../draft'
import { isReviewable } from '../types'
import type { Confidence, ImportIssue, ReviewableImport, StatementField } from '../types'
import { describedBy, FieldNotes } from './FieldNotes'
import { TransactionEditor } from './TransactionEditor'

const CONFIDENCE_LABELS: Record<Confidence, MessageKey> = {
  high: 'High confidence',
  medium: 'Medium confidence',
  low: 'Low confidence',
}

export function ReviewForm({ item }: { item: ReviewableImport }) {
  const { t } = useI18n()
  // The last version the API returned. Issues always describe this version.
  const [saved, setSaved] = useState(item)
  const [draft, setDraft] = useState(() => toDraft(item.reviewed))
  const [acknowledged, setAcknowledged] = useState<string[]>([])
  const [message, setMessage] = useState({ tone: 'success' as 'success' | 'error', text: '' })
  const [pending, startTransition] = useTransition()
  useLoading(pending)

  const { values, invalid } = fromDraft(draft)
  const dirty =
    invalid.length > 0 || JSON.stringify(values) !== JSON.stringify(fromDraft(toDraft(saved.reviewed)).values)
  const errors = saved.issues.filter((issue) => issue.severity === 'error')
  const warnings = saved.issues.filter((issue) => issue.severity === 'warning')
  const ready =
    !dirty && !errors.length && warnings.every((issue) => acknowledged.includes(issue.key))

  // Rows can move while editing, so saved row issues are hidden until rechecked.
  const rowsChanged = draft.transactions.length !== saved.reviewed.transactions.length
  const issuesAt = (path: string): ImportIssue[] => {
    if (invalid.includes(path)) {
      return [
        {
          key: `format:${path}`,
          code: 'format',
          severity: 'error',
          field: path,
          message: t('Enter an amount such as 1234.50 or -1234.50.'),
        },
      ]
    }
    if (rowsChanged && path.startsWith('transactions.')) return []
    return saved.issues.filter((issue) => issue.field === path)
  }

  const describeField = (path: string) => {
    const field = STATEMENT_FIELDS.find(({ name }) => name === path)
    if (field) return t(field.label)
    const row = path.match(/^transactions\.(\d+)/)
    return row
      ? t('Transaction {{number}}', { number: String(Number(row[1]) + 1) })
      : t('Transactions')
  }

  const edit = (next: ReviewDraft) => {
    setDraft(next)
    setMessage({ tone: 'success', text: '' })
  }

  const save = () =>
    startTransition(async () => {
      const result = await saveReviewAction(saved.uuid, saved.revision, values)
      if (result.error !== undefined) {
        setMessage({ tone: 'error', text: result.error })
      } else if (isReviewable(result.item)) {
        setSaved(result.item)
        setDraft(toDraft(result.item.reviewed))
        setAcknowledged([])
        setMessage({ tone: 'success', text: t('Your corrections are saved.') })
      }
    })

  const confirm = () =>
    startTransition(async () => {
      const result = await confirmAction(saved.uuid, saved.revision, acknowledged)
      if (result.error !== undefined) setMessage({ tone: 'error', text: result.error })
    })

  const fieldInput = (name: StatementField, kind: 'text' | 'date' | 'money') => (
    <Input
      id={name}
      type={kind === 'date' ? 'date' : 'text'}
      autoComplete="off"
      maxLength={kind === 'text' ? 200 : undefined}
      className={kind === 'money' ? 'tabular-nums' : undefined}
      value={draft.fields[name]}
      onChange={(event) =>
        edit({ ...draft, fields: { ...draft.fields, [name]: event.target.value } })
      }
      {...describedBy(name, issuesAt(name))}
    />
  )

  return (
    <div className="space-y-8">
      <p className="text-sm text-muted-foreground">
        {t(
          'Compare these values with your statement and correct anything that is wrong. Nothing is added to your account until you confirm.',
        )}
      </p>

      <section className="space-y-4">
        <SuPageHeader as="h2" title={t('Statement details')} />
        <Card>
          <CardContent className="grid gap-x-6 gap-y-5 sm:grid-cols-2">
            {STATEMENT_FIELDS.map(({ name, label, kind }) => {
              const source = saved.extracted.fields[name]
              return (
                <div key={name} className="space-y-1.5">
                  <div className="flex items-center justify-between gap-2">
                    <Label htmlFor={name}>{t(label)}</Label>
                    <Badge variant={source.confidence === 'high' ? 'secondary' : 'outline'}>
                      {source.raw === null
                        ? t('Not found')
                        : t(CONFIDENCE_LABELS[source.confidence])}
                    </Badge>
                  </div>
                  {fieldInput(name, kind)}
                  {source.raw !== null && (
                    <p className="text-xs text-muted-foreground">
                      {t('On the statement: {{value}}', { value: source.raw })}
                    </p>
                  )}
                  <FieldNotes path={name} issues={issuesAt(name)} />
                </div>
              )
            })}
          </CardContent>
        </Card>
      </section>

      <section className="space-y-4">
        <SuPageHeader
          as="h2"
          title={t('Transactions')}
          description={t('Enter fees and insurance premiums as negative amounts.')}
        />
        <Card>
          <CardContent className="space-y-4">
            {saved.extracted.unread_rows.length > 0 && (
              <div className="space-y-1 text-sm">
                <p>{t('Lines that could not be read:')}</p>
                <ul className="list-disc pl-5 text-muted-foreground">
                  {saved.extracted.unread_rows.map((row, index) => (
                    <li key={index}>{row}</li>
                  ))}
                </ul>
              </div>
            )}
            <TransactionEditor
              rows={draft.transactions}
              issuesAt={issuesAt}
              onChange={(transactions) => edit({ ...draft, transactions })}
            />
          </CardContent>
        </Card>
      </section>

      <section className="space-y-4">
        <SuPageHeader as="h2" title={t('Check and confirm')} />
        <Card>
          <CardContent className="space-y-4">
            {errors.length > 0 && (
              <div className="space-y-1">
                <h3 className="font-medium text-destructive">{t('Correct these values')}</h3>
                <ul className="list-disc space-y-1 pl-5">
                  {errors.map((issue) => (
                    <li key={issue.key}>
                      <strong className="font-medium">{describeField(issue.field)}:</strong>{' '}
                      {issue.message}
                    </li>
                  ))}
                </ul>
              </div>
            )}
            {warnings.length > 0 && (
              <fieldset className="space-y-2" disabled={dirty || pending}>
                <legend className="font-medium">
                  {t('Tick each warning once you have checked it')}
                </legend>
                {warnings.map((issue) => (
                  <label key={issue.key} className="flex items-start gap-2.5">
                    <input
                      type="checkbox"
                      className="mt-0.5 size-4 shrink-0 accent-primary"
                      checked={acknowledged.includes(issue.key)}
                      onChange={(event) =>
                        setAcknowledged(
                          event.target.checked
                            ? [...acknowledged, issue.key]
                            : acknowledged.filter((key) => key !== issue.key),
                        )
                      }
                    />
                    <span>
                      <strong className="font-medium">{describeField(issue.field)}:</strong>{' '}
                      {issue.message}
                    </span>
                  </label>
                ))}
              </fieldset>
            )}
            <p id="confirm-hint" className="text-muted-foreground">
              {dirty
                ? t('Save your corrections to check them again before confirming.')
                : ready
                  ? t('Everything is ready to be added to your account.')
                  : t('Resolve the points above before confirming.')}
            </p>
            {message.text && <SuAlert tone={message.tone} message={message.text} />}
            <div className="flex flex-wrap gap-3">
              <Button
                size="lg"
                variant={dirty ? 'default' : 'outline'}
                disabled={pending || !dirty || invalid.length > 0}
                onClick={save}
              >
                {t('Save corrections')}
              </Button>
              <Button
                size="lg"
                aria-describedby="confirm-hint"
                disabled={pending || !ready}
                onClick={confirm}
              >
                {t('Confirm import')}
              </Button>
            </div>
          </CardContent>
        </Card>
      </section>
    </div>
  )
}
