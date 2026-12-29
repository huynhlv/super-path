import 'server-only'

export const API_BASE_URL =
  process.env.API_BASE_URL || 'http://localhost:8000/api/v1'
export const API_TIMEOUT_MS = 10_000
