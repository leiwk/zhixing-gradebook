import { clearSession, readToken } from '../utils/session'

export class ApiError extends Error {
  status: number

  constructor(message: string, status: number) {
    super(message)
    this.name = 'ApiError'
    this.status = status
  }
}

type QueryValue = string | number | boolean | null | undefined

function buildUrl(path: string, params?: Record<string, QueryValue>): string {
  const query = new URLSearchParams()
  if (params) {
    for (const [key, value] of Object.entries(params)) {
      if (value !== null && value !== undefined && value !== '') {
        query.append(key, String(value))
      }
    }
  }
  const suffix = query.toString()
  return `/api${path}${suffix ? `?${suffix}` : ''}`
}

async function request<T>(method: string, path: string, data?: unknown, params?: Record<string, QueryValue>): Promise<T> {
  const headers: Record<string, string> = { Accept: 'application/json' }
  const token = readToken()
  if (token) headers.Authorization = `Bearer ${token}`
  if (data !== undefined) headers['Content-Type'] = 'application/json'
  let response: Response
  try {
    response = await fetch(buildUrl(path, params), {
      method,
      headers,
      body: data === undefined ? undefined : JSON.stringify(data),
    })
  } catch {
    throw new ApiError('无法连接后端服务，请确认 Spring Boot 已启动或 Docker 容器运行正常', 0)
  }
  let payload: { success?: boolean; message?: string; data?: T } | null = null
  try {
    payload = await response.json()
  } catch {
    payload = null
  }
  if (!response.ok || !payload?.success) {
    const message = payload?.message || `请求失败（HTTP ${response.status}）`
    if (response.status === 401 && !path.startsWith('/auth/login')) {
      clearSession()
      if (!window.location.pathname.startsWith('/login')) {
        const redirect = encodeURIComponent(window.location.pathname + window.location.search)
        window.location.assign(`/login?expired=1&redirect=${redirect}`)
      }
    }
    throw new ApiError(message, response.status)
  }
  return payload.data as T
}

export const http = {
  get<T>(path: string, params?: Record<string, QueryValue>): Promise<T> {
    return request<T>('GET', path, undefined, params)
  },
  post<T>(path: string, data?: unknown): Promise<T> {
    return request<T>('POST', path, data)
  },
  put<T>(path: string, data?: unknown): Promise<T> {
    return request<T>('PUT', path, data)
  },
  del<T>(path: string): Promise<T> {
    return request<T>('DELETE', path)
  },
}

export function errorMessage(error: unknown): string {
  if (error instanceof Error) return error.message
  return '操作失败，请稍后重试'
}
