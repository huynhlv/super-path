import type { ReactNode } from "react"
import { cn } from "../../lib/utils"
import {
  Table,
  TableBody,
  TableCaption,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "../ui/table"
import { SuEmptyState } from "./su-empty-state"

export interface SuDataTableColumn<T> {
  id: string
  header: string
  align?: "left" | "center" | "right"
  headerClassName?: string
  cellClassName?: string
  render: (row: T) => ReactNode
}

export interface SuDataTableProps<T> {
  columns: SuDataTableColumn<T>[]
  data: T[]
  getRowKey: (row: T, index: number) => string
  emptyTitle: string
  emptyDescription?: string
  emptyAction?: ReactNode
  caption?: string
  className?: string
}

const ALIGN_CLASS: Record<NonNullable<SuDataTableColumn<unknown>["align"]>, string> = {
  left: "text-left",
  center: "text-center",
  right: "text-right",
}

export function SuDataTable<T>({
  columns,
  data,
  getRowKey,
  emptyTitle,
  emptyDescription,
  emptyAction,
  caption,
  className,
}: SuDataTableProps<T>) {
  if (data.length === 0) {
    return (
      <SuEmptyState
        title={emptyTitle}
        description={emptyDescription}
        action={emptyAction}
        className={className}
      />
    )
  }

  return (
    <div
      className={cn(
        "overflow-hidden rounded-xl border border-border bg-card",
        className,
      )}
    >
      <Table>
        {caption && <TableCaption className="sr-only">{caption}</TableCaption>}
        <TableHeader className="bg-muted/50">
          <TableRow className="hover:bg-transparent">
            {columns.map((column) => (
              <TableHead
                key={column.id}
                scope="col"
                className={cn(
                  "text-xs uppercase tracking-wider",
                  ALIGN_CLASS[column.align ?? "left"],
                  column.headerClassName,
                )}
              >
                {column.header}
              </TableHead>
            ))}
          </TableRow>
        </TableHeader>
        <TableBody>
          {data.map((row, index) => (
            <TableRow key={getRowKey(row, index)}>
              {columns.map((column) => (
                <TableCell
                  key={column.id}
                  className={cn(
                    ALIGN_CLASS[column.align ?? "left"],
                    column.cellClassName,
                  )}
                >
                  {column.render(row)}
                </TableCell>
              ))}
            </TableRow>
          ))}
        </TableBody>
      </Table>
    </div>
  )
}
