import { cn } from "../../lib/utils"
import { Card, CardContent, CardHeader, CardTitle } from "../ui/card"

export type SuStatTone = "default" | "positive" | "negative" | "brand"

export interface SuStatCardProps {
  label: string
  value: string
  hint?: string
  tone?: SuStatTone
  className?: string
}

const TONE_CLASS: Record<SuStatTone, string> = {
  default: "text-foreground",
  positive: "text-emerald-600 dark:text-emerald-400",
  negative: "text-destructive",
  brand: "text-brand-foreground dark:text-brand",
}

export function SuStatCard({
  label,
  value,
  hint,
  tone = "default",
  className,
}: SuStatCardProps) {
  return (
    <Card size="sm" className={cn("h-full", className)}>
      <CardHeader>
        <CardTitle className="text-xs font-medium text-muted-foreground">
          {label}
        </CardTitle>
      </CardHeader>
      <CardContent className="space-y-1">
        <p
          className={cn(
            "text-xl font-semibold tracking-tight tabular-nums",
            TONE_CLASS[tone],
          )}
        >
          {value}
        </p>
        {hint && <p className="text-xs text-muted-foreground">{hint}</p>}
      </CardContent>
    </Card>
  )
}
