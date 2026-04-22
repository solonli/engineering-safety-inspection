import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import type { UserInfo } from '@/api/auth'
import { login as loginApi, getUserInfo } from '@/api/auth'

export const useUserStore = defineStore('user', () => {
  const userInfo = ref<UserInfo | null>(null)
  const token = ref<string>(localStorage.getItem('token') || '')

  const isLoggedIn = computed(() => !!token.value)
  const userName = computed(() => userInfo.value?.name || '用户')

  async function login(phone: string, password: string) {
    const res = await loginApi({ phone, password })
    token.value = res.access_token
    userInfo.value = res
    localStorage.setItem('token', res.access_token)
    localStorage.setItem('userInfo', JSON.stringify(res))
    return res
  }

  async function fetchUserInfo() {
    try {
      const res = await getUserInfo()
      userInfo.value = res
      localStorage.setItem('userInfo', JSON.stringify(res))
    } catch {
      const cached = localStorage.getItem('userInfo')
      if (cached) {
        userInfo.value = JSON.parse(cached)
      }
    }
  }

  function logout() {
    token.value = ''
    userInfo.value = null
    localStorage.removeItem('token')
    localStorage.removeItem('userInfo')
  }

  function initFromCache() {
    const cached = localStorage.getItem('userInfo')
    if (cached && token.value) {
      userInfo.value = JSON.parse(cached)
    }
  }

  return { userInfo, token, isLoggedIn, userName, login, fetchUserInfo, logout, initFromCache }
})
