// Base URL of the backend, e.g. https://hustler-shield-api.onrender.com
// Leave VITE_API_URL unset in local development: the empty base keeps requests
// relative (/api/...), and the Vite dev server proxies them to the backend.
// Vite inlines this value at build time, so redeploy after changing it.
const API_BASE_URL = (import.meta.env.VITE_API_URL || '').trim().replace(/\/+$/, '')

// Join the base and an API path with exactly one slash between them.
export function apiUrl(path) {
  return `${API_BASE_URL}/${path.replace(/^\/+/, '')}`
}
