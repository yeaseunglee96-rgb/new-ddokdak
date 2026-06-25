import { defineStore } from 'pinia'
import api from '@/api'

export const useAuthStore = defineStore('auth', {
  state: () => ({
    username: null as string | null,
    isAuthenticated: false,
    checked: false,
  }),
  actions: {
    async fetchSession() {
      try {
        const { data } = await api.get('/accounts/api/session/')
        this.isAuthenticated = data.authenticated
        this.username = data.username
      } catch {
        this.isAuthenticated = false
        this.username = null
      } finally {
        this.checked = true
      }
    },
    async login(username: string, password: string) {
      const { data } = await api.post('/accounts/api/login/', { username, password })
      this.isAuthenticated = data.authenticated
      this.username = data.username
    },
    async logout() {
      await api.post('/accounts/api/logout/')
      this.isAuthenticated = false
      this.username = null
    },
  },
})
