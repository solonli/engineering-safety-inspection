import request from './index'

export interface LoginParams {
  username: string
  password: string
}

export interface UserInfo {
  id: number
  username: string
  real_name: string
  role: string
  avatar?: string
}

export interface LoginResult {
  access_token: string
  token_type: string
  user_id: number
  username: string
  role: string
}

// 登录
export function login(data: LoginParams) {
  return request.post<LoginResult>('/api/v1/auth/login', data)
}

// 获取当前用户信息
export function getUserInfo() {
  return request.get<UserInfo>('/api/v1/auth/userinfo')
}

// 修改密码
export function changePassword(data: { old_password: string; new_password: string }) {
  return request.put('/api/v1/auth/password', data)
}

// 退出登录
export function logout() {
  return request.post('/api/v1/auth/logout')
}
