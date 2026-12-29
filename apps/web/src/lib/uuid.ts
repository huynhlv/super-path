/** Identifiers come from the browser, so check them before they become part of an API path. */
export const isUuid = (value: string): boolean =>
  /^[\da-f]{8}(?:-[\da-f]{4}){3}-[\da-f]{12}$/i.test(value)

/** Enough to tell rows apart in a table; the item's own page shows all of it. */
export const shortUuid = (value: string): string => value.slice(0, 8)
