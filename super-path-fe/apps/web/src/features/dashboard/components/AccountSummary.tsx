import { Badge, Card, CardContent, SuPageHeader } from '@superpath/ui'
import { getI18n } from '@/lib/i18n-server'
import type { AccountSummaryData } from '../types'

export interface AccountSummaryProps {
  account: AccountSummaryData
}

export async function AccountSummary({ account }: AccountSummaryProps) {
  const { t, formatDate, formatMoney } = await getI18n()

  return (
    <div className="space-y-4">
      <SuPageHeader
        eyebrow={t('Member account')}
        title={t('Good to see you, {{name}}', { name: account.member_name })}
        actions={
          <Badge
            variant="secondary"
            className="border border-brand/40 bg-brand/20 text-brand-foreground"
          >
            {t('Synthetic data')}
          </Badge>
        }
      />

      <Card>
        <CardContent className="flex flex-col gap-6 sm:flex-row sm:items-end sm:justify-between">
          <div className="space-y-1">
            <h2 className="text-lg font-semibold text-foreground">
              {account.fund_name}
            </h2>
            <p className="text-sm text-muted-foreground">
              {formatDate(account.statement_period.start)} –{' '}
              {formatDate(account.statement_period.end)}
            </p>
          </div>
          <div className="space-y-1 sm:text-right">
            <p className="text-xs font-medium uppercase tracking-wider text-muted-foreground">
              {t('Current balance')}
            </p>
            <p className="text-3xl font-bold tracking-tight tabular-nums text-foreground">
              {formatMoney(account.closing_balance_cents)}
            </p>
            <p className="text-xs text-muted-foreground">
              {t('Opening balance')}{' '}
              <strong className="font-medium tabular-nums text-foreground">
                {formatMoney(account.opening_balance_cents)}
              </strong>
            </p>
          </div>
        </CardContent>
      </Card>
    </div>
  )
}
