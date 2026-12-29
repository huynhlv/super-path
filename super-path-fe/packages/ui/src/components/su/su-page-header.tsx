import type { ReactNode } from "react"
import { cn } from "../../lib/utils"

export interface SuPageHeaderProps {
  eyebrow?: string
  title: string
  description?: string
  actions?: ReactNode
  as?: "h1" | "h2"
  className?: string
}

export function SuPageHeader({
  eyebrow,
  title,
  description,
  actions,
  as = "h1",
  className,
}: SuPageHeaderProps) {
  const Heading = as

  return (
    <div
      className={cn(
        "flex flex-wrap items-end justify-between gap-4",
        className,
      )}
    >
      <div className="space-y-1">
        {eyebrow && (
          <p className="text-xs font-medium uppercase tracking-wider text-muted-foreground">
            {eyebrow}
          </p>
        )}
        <Heading
          className={cn(
            "font-semibold tracking-tight text-foreground",
            as === "h1" ? "text-2xl sm:text-3xl" : "text-xl",
          )}
        >
          {title}
        </Heading>
        {description && (
          <p className="text-sm text-muted-foreground">{description}</p>
        )}
      </div>
      {actions && <div className="flex items-center gap-2">{actions}</div>}
    </div>
  )
}
