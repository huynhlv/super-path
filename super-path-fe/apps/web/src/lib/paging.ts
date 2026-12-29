/** One page of a list from the API. `next` is the cursor of the page after it. */
export interface CursorPage<T> {
  next: string | null
  results: T[]
}

/** `path` with the values that are set. Cursors need the encoding this does. */
export function withQuery(path: string, values: Record<string, string | undefined>): string {
  const query = new URLSearchParams()
  for (const [name, value] of Object.entries(values)) {
    if (value) query.set(name, value)
  }
  return query.size ? `${path}?${query}` : path
}
