import type { UserProfile } from '../Leixing'

const TOKEN_KEY = 'zhixing_token'
const PROFILE_KEY = 'zhixing_profile'

// 旧版本把登录信息保存在 localStorage 中。现在每次进入系统都必须重新登录，
// 这里清理旧版本留下的数据，避免升级后仍被旧令牌直接带入工作台。
try {
  localStorage.removeItem(TOKEN_KEY)
  localStorage.removeItem(PROFILE_KEY)
  localStorage.removeItem('zhixing_remember')
} catch {
  // 浏览器禁用 localStorage 时无需处理，登录状态本来也只保存在当前页面内存中。
}

// 登录状态只保存在当前页面的 JavaScript 内存中：
// 在同一页面内通过路由切换可以保持登录，刷新或重新进入系统则回到登录页。
let memoryToken = ''
let memoryProfile: UserProfile | null = null

export function readToken(): string {
  return memoryToken
}

export function readProfile(): UserProfile | null {
  return memoryProfile
}

export function saveSession(token: string, profile: UserProfile): void {
  memoryToken = token
  memoryProfile = profile
}

export function saveProfile(profile: UserProfile): void {
  memoryProfile = profile
}

export function clearSession(): void {
  memoryToken = ''
  memoryProfile = null
}
