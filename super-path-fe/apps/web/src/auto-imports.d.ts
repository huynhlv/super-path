// Names that every file in src/ can use without importing them.
//
// To add one, add a line here. TypeScript reads this file for types, and
// auto-import-loader.mjs reads the `const` lines and adds the real import to each
// file that uses the name. Nothing is attached to globalThis, so server and
// client code stay separate and unused components stay out of the bundle.
//
// List only general-purpose names here: UI components and language helpers.
// Business types and constants are imported from the feature that owns them.
//
// Keep each `const` in the form: const Name: typeof import('module').Name

declare global {
  // UI components
  const Alert: typeof import('@superpath/ui').Alert
  const AlertAction: typeof import('@superpath/ui').AlertAction
  const AlertDescription: typeof import('@superpath/ui').AlertDescription
  const AlertTitle: typeof import('@superpath/ui').AlertTitle
  const Badge: typeof import('@superpath/ui').Badge
  const Button: typeof import('@superpath/ui').Button
  const Card: typeof import('@superpath/ui').Card
  const CardAction: typeof import('@superpath/ui').CardAction
  const CardContent: typeof import('@superpath/ui').CardContent
  const CardDescription: typeof import('@superpath/ui').CardDescription
  const CardFooter: typeof import('@superpath/ui').CardFooter
  const CardHeader: typeof import('@superpath/ui').CardHeader
  const CardTitle: typeof import('@superpath/ui').CardTitle
  const Input: typeof import('@superpath/ui').Input
  const Label: typeof import('@superpath/ui').Label
  const Select: typeof import('@superpath/ui').Select
  const SelectContent: typeof import('@superpath/ui').SelectContent
  const SelectGroup: typeof import('@superpath/ui').SelectGroup
  const SelectItem: typeof import('@superpath/ui').SelectItem
  const SelectLabel: typeof import('@superpath/ui').SelectLabel
  const SelectSeparator: typeof import('@superpath/ui').SelectSeparator
  const SelectTrigger: typeof import('@superpath/ui').SelectTrigger
  const SelectValue: typeof import('@superpath/ui').SelectValue
  const Skeleton: typeof import('@superpath/ui').Skeleton
  const SuAlert: typeof import('@superpath/ui').SuAlert
  const SuBrandMark: typeof import('@superpath/ui').SuBrandMark
  const SuDataTable: typeof import('@superpath/ui').SuDataTable
  const SuEmptyState: typeof import('@superpath/ui').SuEmptyState
  const SuLoading: typeof import('@superpath/ui').SuLoading
  const SuLoadingOverlay: typeof import('@superpath/ui').SuLoadingOverlay
  const SuPageHeader: typeof import('@superpath/ui').SuPageHeader
  const SuStatCard: typeof import('@superpath/ui').SuStatCard
  const Table: typeof import('@superpath/ui').Table
  const TableBody: typeof import('@superpath/ui').TableBody
  const TableCaption: typeof import('@superpath/ui').TableCaption
  const TableCell: typeof import('@superpath/ui').TableCell
  const TableFooter: typeof import('@superpath/ui').TableFooter
  const TableHead: typeof import('@superpath/ui').TableHead
  const TableHeader: typeof import('@superpath/ui').TableHeader
  const TableRow: typeof import('@superpath/ui').TableRow

  // Language: useI18n in client components, getI18n in server code
  const useI18n: typeof import('@/lib/i18n-client').useI18n
  const getI18n: typeof import('@/lib/i18n-server').getI18n
  const LOCALE_OPTIONS: typeof import('@/lib/i18n').LOCALE_OPTIONS

  // The loading screen, for client components that wait for a server action
  const useLoading: typeof import('@/lib/loading-client').useLoading

  // Types
  type Locale = import('@/lib/i18n').Locale
  type MessageKey = import('@/lib/i18n').MessageKey
  type SuDataTableColumn<T> = import('@superpath/ui').SuDataTableColumn<T>
}

export {}
