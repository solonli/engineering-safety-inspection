import { requestWithFallback } from './index'

const mockUser = {
  id: 1,
  name: '张安全',
  phone: '13800138000',
  role: '安全巡查员',
  avatar: '',
  access_token: 'mock-jwt-token-12345',
}

export interface LoginParams {
  phone: string
  password: string
}

export interface UserInfo {
  id: number
  name: string
  phone: string
  role: string
  avatar: string
  access_token: string
}

export async function login(params: LoginParams): Promise<UserInfo> {
  return requestWithFallback<UserInfo>(
    { url: '/auth/login', method: 'post', data: params },
    { ...mockUser, phone: params.phone }
  )
}

export async function getUserInfo(): Promise<UserInfo> {
  return requestWithFallback<UserInfo>(
    { url: '/auth/me', method: 'get' },
    mockUser
  )
}

export async function logout(): Promise<void> {
  try {
    await requestWithFallback(
      { url: '/auth/logout', method: 'post' },
      null
    )
  } finally {
    localStorage.removeItem('token')
  }
}
