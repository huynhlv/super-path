import { cn } from "../../lib/utils"

export interface SuBrandMarkProps {
  name?: string
  initials?: string
  size?: "sm" | "md"
  className?: string
}

export function SuBrandMark({
  name = "SuperPath",
  initials = "SP",
  size = "md",
  className,
}: SuBrandMarkProps) {
  return (
    <div className={cn("inline-flex items-center gap-2.5", className)}>
      <span
        aria-hidden="true"
        className={cn(
          "inline-flex items-center justify-center rounded-lg bg-brand font-bold text-brand-foreground",
          size === "sm" ? "size-8 text-xs" : "size-9 text-sm",
        )}
      >
        {initials}
      </span>
      <strong className="text-lg font-semibold tracking-tight text-foreground">
        {name}
      </strong>
    </div>
  )
}
