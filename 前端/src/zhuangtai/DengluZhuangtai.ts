import { defineStore } from 'pinia'
import { http } from '../jiekou/Qingqiu'
import type { LoginResponse, Role, UserProfile } from '../Leixing'
import { clearSession, readProfile, readToken, saveProfile, saveSession } from '../gongju/Huihua'

interface AuthState {
  token: string
  profile: UserProfile | null
}

export const useAuthStore = defineStore('auth', {
  state: (): AuthState => ({
    token: readToken(),
    profile: readProfile(),
  }),
  getters: {
    isLoggedIn: (state) => Boolean(state.token && state.profile),
    role: (state): Role | null => state.profile?.role || null,
  },
  actions: {
    async login(username: string, password: string) {
      const response = await http.post<LoginResponse>('/auth/login', { username, password })
      this.token = response.token
      this.profile = response.profile
      saveSession(response.token, response.profile)
    },
    async refreshMe() {
      const profile = await http.get<UserProfile>('/auth/me')
      this.profile = profile
      saveProfile(profile)
    },
    logout() {
      clearSession()
      this.token = ''
      this.profile = null
    },
  },
})
