const sessionKey = 'github-analytics-session'
let tokens = JSON.parse(sessionStorage.getItem(sessionKey) || 'null')
let refreshing

export const signedIn = () => Boolean(tokens?.access_token)

export function saveSession(value) {
  tokens = value
  if (value) sessionStorage.setItem(sessionKey, JSON.stringify(value))
  else sessionStorage.removeItem(sessionKey)
}

export class ApiError extends Error {
  constructor(status, detail) {
    super(detail)
    this.status = status
  }
}

async function request(path, { method = 'GET', body, token } = {}) {
  const headers = {}
  if (token) headers.Authorization = `Bearer ${token}`
  if (body !== undefined) headers['Content-Type'] = 'application/json'
  const response = await fetch(path, {
    method, headers, body: body === undefined ? undefined : JSON.stringify(body),
    credentials: 'same-origin', cache: 'no-store',
  })
  if (response.status === 204) return null
  const result = await response.json().catch(() => null)
  if (!response.ok) {
    throw new ApiError(response.status, typeof result?.detail === 'string'
      ? result.detail : `Ошибка запроса (${response.status})`)
  }
  return result
}

export async function finishLogin(query) {
  saveSession(await request(`/api/auth/github/callback?${query}`))
}

export async function api(path, options = {}) {
  const session = tokens
  try {
    return await request(`/api${path}`, { ...options, token: session?.access_token })
  } catch (error) {
    if (error.status !== 401 || !session?.refresh_token) throw error
    if (tokens?.refresh_token !== session.refresh_token) throw error
    if (tokens === session) {
      refreshing ??= request('/api/auth/refresh', { method: 'POST', token: session.refresh_token })
        .then(result => { if (tokens === session) saveSession({ ...session, ...result }) })
        .catch(error => {
          if (error.status === 401 && tokens === session) saveSession(null)
          throw error
        })
        .finally(() => { refreshing = undefined })
      await refreshing
    }
    if (!signedIn()) throw error
    return request(`/api${path}`, { ...options, token: tokens.access_token })
  }
}
