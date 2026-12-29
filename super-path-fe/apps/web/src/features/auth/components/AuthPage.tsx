import type { ReactNode } from 'react'
import { Card, CardContent, CardHeader, CardTitle, SuBrandMark } from '@superpath/ui'
import { LanguageSelect } from './LanguageSelect'

/** The frame of the pages for signed-out visitors. */
export function AuthPage({
  title,
  footer,
  children,
}: {
  title: string
  footer: ReactNode
  children: ReactNode
}) {
  return (
    <main className="flex min-h-screen items-center justify-center bg-background p-6">
      <div className="w-full max-w-md space-y-6">
        <div className="flex items-center justify-between gap-4">
          <SuBrandMark />
          <LanguageSelect />
        </div>

        <Card className="p-6">
          <CardHeader className="px-0 pt-0">
            <CardTitle className="text-xl font-semibold tracking-tight">
              <h1>{title}</h1>
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-6 px-0 pb-0">
            {children}
            <p className="text-center text-sm text-muted-foreground">{footer}</p>
          </CardContent>
        </Card>
      </div>
    </main>
  )
}
