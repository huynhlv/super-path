import { Loader2Icon } from "lucide-react"

export interface SuLoadingOverlayProps {
  open: boolean
  label?: string
}

/** Covers the whole screen, and blocks clicks, while something loads. */
export function SuLoadingOverlay({ open, label }: SuLoadingOverlayProps) {
  return (
    // Always present, so that screen readers announce the label when it appears.
    <div role="status">
      {open && (
        <div className="fixed inset-0 z-100 flex animate-in flex-col items-center justify-center gap-3 bg-background/70 duration-150 fade-in">
          <Loader2Icon aria-hidden className="size-10 animate-spin text-brand" />
          {label && <p className="text-sm font-medium">{label}</p>}
        </div>
      )}
    </div>
  )
}
