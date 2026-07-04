import { createPinia, setActivePinia } from 'pinia'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { getMe, login as loginApi } from '../api/auth'
import { useAuthStore } from './auth'

vi.mock('../api/auth', () => ({
  login: vi.fn(),
  getMe: vi.fn()
}))

describe('useAuthStore', () => {
  beforeEach(() => {
    setActivePinia(createPinia())
  })

  it('logs in, fetches current user, and persists auth state', async () => {
    loginApi.mockResolvedValue({ data: { access_token: 'test-token' } })
    getMe.mockResolvedValue({
      data: {
        id: 1,
        username: 'admin',
        role: 'admin',
        is_active: true
      }
    })

    const auth = useAuthStore()
    await auth.login({ username: 'admin', password: '123456' })

    expect(auth.token).toBe('test-token')
    expect(auth.user.username).toBe('admin')
    expect(auth.isAdmin).toBe(true)
    expect(localStorage.getItem('token')).toBe('test-token')
  })

  it('clears token and user on logout', () => {
    localStorage.setItem('token', 'old-token')
    localStorage.setItem('user', JSON.stringify({ username: 'u1' }))

    const auth = useAuthStore()
    auth.token = 'old-token'
    auth.user = { username: 'u1' }

    auth.logout()

    expect(auth.token).toBeNull()
    expect(auth.user).toBeNull()
    expect(localStorage.getItem('token')).toBeNull()
    expect(localStorage.getItem('user')).toBeNull()
  })
})
