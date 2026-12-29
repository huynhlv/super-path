/** Turns the API's nested validation errors into one message per path. */
export function flattenErrors(
  errors: unknown,
  path = '',
  found: Record<string, string> = {},
): Record<string, string> {
  if (Array.isArray(errors) && typeof errors[0] === 'string') {
    found[path] = errors[0]
  } else if (errors && typeof errors === 'object') {
    for (const [key, value] of Object.entries(errors)) {
      flattenErrors(value, path ? `${path}.${key}` : key, found)
    }
  }
  return found
}
