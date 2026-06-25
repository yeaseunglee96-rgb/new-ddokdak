import { defineStore } from 'pinia'
import api from '@/api'

export const useAuthStore = defineStore('auth', {
  state: () => ({
    user: null as any,
    isAuthenticated: false,
  }),
  actions: {
    async fetchUser() {
      try {
        const response = await api.get('/accounts/api/session-check/')
        if (response.data.isAuthenticated) {
          this.user = response.data.user
          this.isAuthenticated = true
        } else {
          this.user = null
          this.isAuthenticated = false
        }
      } catch {
        this.user = null
        this.isAuthenticated = false
      }
    },
    async logout() {
      try {
        await api.post('/accounts/api/logout/')
        this.user = null
        this.isAuthenticated = false
      } catch (error) {
        console.error('Logout failed', error)
      }
    }
  }
})
