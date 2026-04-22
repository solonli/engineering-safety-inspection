import axios from 'axios'
import type { AxiosInstance, AxiosRequestConfig, InternalAxiosRequestConfig, AxiosResponse } from 'axios'

const BASE_URL = '/api/v1'

const instance: AxiosInstance = axios.create({
  baseURL: BASE_URL,
  timeout: 15000,
  headers: {
    'Content-Type': 'application/json',
  },
})

// Request interceptor
instance.interceptors.request.use(
  (config: InternalAxiosRequestConfig) => {
    const token = localStorage.getItem('token')
    if (token && config.headers) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => Promise.reject(error)
)

// Response interceptor
instance.interceptors.response.use(
  (response: AxiosResponse) => {
    const { data } = response
    if (data.code === 0 || data.code === 200) {
      return data
    }
    // Token expired
    if (data.code === 401) {
      localStorage.removeItem('token')
      window.location.href = '/login'
      return Promise.reject(new Error('登录已过期'))
    }
    return Promise.reject(new Error(data.message || '请求失败'))
  },
  (error) => {
    console.warn('API request failed, using mock data fallback:', error.message)
    return Promise.reject(error)
  }
)

// Wrapper that falls back to mock data
export async function requestWithFallback<T>(
  config: AxiosRequestConfig,
  mockData: T
): Promise<T> {
  try {
    const res = await instance(config)
    return (res as any).data || res
  } catch {
    console.warn('Using mock data fallback')
    return mockData
  }
}

export default instance
