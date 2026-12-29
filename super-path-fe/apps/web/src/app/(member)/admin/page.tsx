import type { Metadata } from 'next'
import { Suspense } from 'react'
import Link from 'next/link'
import { SuLoading, SuPageHeader } from '@superpath/ui'
import { AdminImportList } from '@/features/admin/components/AdminImportList'
import { OverviewSection } from '@/features/admin/components/OverviewSection'
import { readView, VIEWS } from '@/features/admin/constants'
import { getI18n } from '@/lib/i18n-server'

export async function generateMetadata(): Promise<Metadata> {
  const { t } = await getI18n()
  return { title: t('Statement imports') }
}

export default async function AdminPage({ searchParams }: PageProps<'/admin'>) {
  const [{ t }, query] = await Promise.all([getI18n(), searchParams])
  const view = readView(query.view)

  return (
    <>
      <SuPageHeader
        eyebrow={t('Administration')}
        title={t('Statement imports')}
        description={t(
          'How imports are going for every member. Names, file names and statement values are never shown here.',
        )}
      />
      <Suspense fallback={<SuLoading label={t('Loading…')} className="h-24" />}>
        <OverviewSection />
      </Suspense>
      <section className="space-y-4">
        <SuPageHeader as="h2" title={t('Imports')} />
        <nav aria-label={t('Filter by status')} className="flex flex-wrap gap-1">
          {VIEWS.map(({ value, label }) => (
            <Link
              key={value}
              href={`/admin?view=${value}`}
              aria-current={value === view ? 'page' : undefined}
              className="rounded-lg px-2.5 py-1.5 text-sm text-muted-foreground hover:bg-muted aria-[current]:bg-muted aria-[current]:font-medium aria-[current]:text-foreground"
            >
              {t(label)}
            </Link>
          ))}
        </nav>
        <Suspense
          key={view}
          fallback={<SuLoading label={t('Loading…')} className="h-64" />}
        >
          <AdminImportList view={view} />
        </Suspense>
      </section>
    </>
  )
}
