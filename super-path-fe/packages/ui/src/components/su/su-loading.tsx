import { cn } from "../../lib/utils"
import { Skeleton } from "../ui/skeleton"

export interface SuLoadingProps {
  /** Announced to screen readers; not visible. */
  label: string
  /** Set a height close to the content's, so the page does not jump. */
  className?: string
}

export function SuLoading({ label, className }: SuLoadingProps) {
  return (
    <div role="status">
      <span className="sr-only">{label}</span>
      <Skeleton className={cn("h-32 w-full rounded-xl", className)} />
    </div>
  )
}
