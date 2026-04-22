import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { login as loginApi, getUserInfo, type LoginParams, type UserInfo } from '@/api/auth'

export const useUserStore = defineStore('user', () => {
  const token = ref<string>(localStorage.getItem('token') || '')
  const user = ref<UserInfo | null>(null)

  // 从localStorage恢复用户信息
  const savedUser = localStorage.getItem('user')
  if (savedUser) {
    try {
      user.value = JSON.parse(savedUser)
    } catch (e) {
      localStorage.removeItem('user')
    }
  }

  const isLoggedIn = computed(() => !!token.value)
  const userName = computed(() => user.value?.real_name || user.value?.username || '')
  const userRole = computed(() => user.value?.role || '')

  // 登录
  async function login(params: LoginParams) {
    const res = await loginApi(params)
    token.value = res.data.access_token
    user.value = {
      id: res.data.user_id,
      username: res.data.username,
      real_name: res.data.username,
      role: res.data.role,
    }
    localStorage.setItem('token', res.data.access_token)
    localStorage.setItem('user', JSON.stringify(user.value))
    return res
  }

  // 获取用户信息
  async function fetchUserInfo() {
    const res = await getUserInfo()
    user.value = res.data
    localStorage.setItem('user', JSON.stringify(res.data))
    return res.data
  }

  // 退出登录
  function logout() {
    token.value = ''
    user.value = null
    localStorage.removeItem('token')
    localStorage.removeItem('user')
  }

  return {
    token,
    user,
    isLoggedIn,
    userName,
    userRole,
    login,
    fetchUserInfo,
    logout,
  }
})
