import Link from 'next/link'

export interface PaginationProps {
  page: number
  pages: number
  hrefFor: (page: number) => string
}

export async function Pagination({ page, pages, hrefFor }: PaginationProps) {
  const { t } = await getI18n()
  if (pages <= 1) return null
  const link = 'font-medium underline underline-offset-4'
  return (
    <nav aria-label={t('Pages')} className="flex items-center gap-4 text-sm">
      {page > 1 && (
        <Link href={hrefFor(page - 1)} className={link}>
          {t('Previous')}
        </Link>
      )}
      <span className="text-muted-foreground">
        {t('Page {{page}} of {{pages}}', { page: String(page), pages: String(pages) })}
      </span>
      {page < pages && (
        <Link href={hrefFor(page + 1)} className={link}>
          {t('Next')}
        </Link>
      )}
    </nav>
  )
}
