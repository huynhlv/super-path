'use client'

import { useActionState, useState } from 'react'
import { Button, Card, CardContent, Input, Label, SuAlert } from '@superpath/ui'
import { useI18n } from '@/lib/i18n-client'
import { useLoading } from '@/lib/loading-client'
import { uploadAction } from '../actions'
import { MAX_UPLOAD_BYTES } from '../constants'

export function UploadForm() {
  const { t } = useI18n()
  const [state, action, pending] = useActionState(uploadAction, { error: '' })
  useLoading(pending)
  const [tooLarge, setTooLarge] = useState(false)
  const error = tooLarge ? t('The file is larger than 5 MB.') : state.error

  return (
    <Card>
      <CardContent>
        <form action={action} className="space-y-4">
          <div className="space-y-1.5">
            <Label htmlFor="statement-file">{t('Statement PDF')}</Label>
            <Input
              id="statement-file"
              name="file"
              type="file"
              accept=".pdf,application/pdf"
              required
              aria-describedby="statement-file-hint"
              aria-invalid={!!error}
              className="h-10"
              onChange={(event) =>
                setTooLarge((event.target.files?.[0]?.size ?? 0) > MAX_UPLOAD_BYTES)
              }
            />
            <p id="statement-file-hint" className="text-sm text-muted-foreground">
              {t(
                'PDF up to 5 MB. This is a demonstration: use synthetic statements only, never real member data.',
              )}
            </p>
          </div>
          {error && <SuAlert tone="error" message={error} />}
          <Button type="submit" size="lg" disabled={pending || tooLarge}>
            {pending ? t('Uploading…') : t('Upload statement')}
          </Button>
        </form>
      </CardContent>
    </Card>
  )
}
