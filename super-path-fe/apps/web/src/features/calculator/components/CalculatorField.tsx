import { Input, Label } from '@superpath/ui'

export interface CalculatorFieldProps {
  /** The value's path in the API request. Also the input's id. */
  path: string
  label: string
  value: string
  kind?: 'text' | 'age' | 'money' | 'percent'
  hint?: string
  error?: string
  onChange: (value: string) => void
}

const UNITS = { text: '', age: '', money: '$', percent: '%' }

export function CalculatorField({
  path,
  label,
  value,
  kind = 'text',
  hint,
  error,
  onChange,
}: CalculatorFieldProps) {
  const unit = UNITS[kind]
  return (
    <div className="space-y-1.5">
      <Label htmlFor={path}>
        {label}
        {unit && <span className="text-muted-foreground">({unit})</span>}
      </Label>
      <Input
        id={path}
        type="text"
        inputMode={kind === 'text' ? undefined : kind === 'age' ? 'numeric' : 'decimal'}
        autoComplete="off"
        required
        maxLength={kind === 'text' ? 40 : 20}
        className={kind === 'text' ? undefined : 'tabular-nums'}
        value={value}
        aria-invalid={!!error}
        aria-describedby={`${path}-notes`}
        onChange={(event) => onChange(event.target.value)}
      />
      <div id={`${path}-notes`} className="space-y-0.5 text-xs">
        {error && <p className="text-destructive">{error}</p>}
        {hint && <p className="text-muted-foreground">{hint}</p>}
      </div>
    </div>
  )
}
