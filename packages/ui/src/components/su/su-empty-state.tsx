import type { ReactNode } from "react"
import { cn } from "../../lib/utils"
import { Card, CardContent } from "../ui/card"

export interface SuEmptyStateProps {
  title: string
  description?: string
  icon?: ReactNode
  action?: ReactNode
  headingLevel?: "h1" | "h2" | "h3"
  className?: string
}

export function SuEmptyState({
  title,
  description,
  icon,
  action,
  headingLevel = "h3",
  className,
}: SuEmptyStateProps) {
  const Heading = headingLevel

  return (
    <Card className={className}>
      <CardContent
        className={cn(
          "flex flex-col items-center justify-center gap-2 py-10 text-center",
        )}
      >
        {icon && <div className="mb-1 text-muted-foreground">{icon}</div>}
        <Heading className="text-base font-medium text-foreground">
          {title}
        </Heading>
        {description && (
          <p className="max-w-md text-sm text-muted-foreground">{description}</p>
        )}
        {action && <div className="mt-3">{action}</div>}
      </CardContent>
    </Card>
  )
}
