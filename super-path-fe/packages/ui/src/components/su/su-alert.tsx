import type { ReactNode } from "react"
import { Alert, AlertAction, AlertDescription } from "../ui/alert"

export type SuAlertTone = "error" | "warning" | "info" | "success"

export interface SuAlertProps {
  tone?: SuAlertTone
  message: string
  action?: ReactNode
  className?: string
}

const TONE_VARIANT_MAP = {
  error: "destructive",
  warning: "warning",
  info: "info",
  success: "success",
} as const

export function SuAlert({
  tone = "info",
  message,
  action,
  className,
}: SuAlertProps) {
  const role = tone === "error" || tone === "warning" ? "alert" : "status"

  return (
    <Alert variant={TONE_VARIANT_MAP[tone]} role={role} className={className}>
      <AlertDescription className="text-current">{message}</AlertDescription>
      {action && <AlertAction>{action}</AlertAction>}
    </Alert>
  )
}
