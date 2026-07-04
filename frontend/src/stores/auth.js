import { defineStore } from 'pinia'
import { getMe, login as loginApi } from '../api/auth'

export const useAuthStore = defineStore('auth', {
  state: () => ({
    token: localStorage.getItem('token'),
    user: JSON.parse(localStorage.getItem('user') || 'null')
  }),
  getters: {
    isLoggedIn: (state) => Boolean(state.token),
    isAdmin: (state) => state.user?.role === 'admin'
  },
  actions: {
    async login(payload) {
      this.token = null
      this.user = null
      localStorage.removeItem('token')
      localStorage.removeItem('user')

      const { data } = await loginApi(payload)
      this.token = data.access_token
      localStorage.setItem('token', data.access_token)
      try {
        await this.fetchMe()
      } catch (error) {
        this.logout()
        throw error
      }
    },
    async fetchMe() {
      const { data } = await getMe()
      this.user = data
      localStorage.setItem('user', JSON.stringify(data))
    },
    logout() {
      this.token = null
      this.user = null
      localStorage.removeItem('token')
      localStorage.removeItem('user')
    }
  }
})
