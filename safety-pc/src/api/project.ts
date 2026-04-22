import request from './index'

export interface Project {
  id: number
  name: string
  type: string
  address: string
  system_id: number
  system_name?: string
  status: number // 0: 在建 1: 已完工 2: 已停工
  manager?: string
  phone?: string
  created_at: string
  updated_at: string
}

// 获取项目列表
export function getProjectList(params?: any) {
  return request.get<{ list: Project[]; total: number }>('/api/v1/projects', params)
}

// 获取项目详情
export function getProjectDetail(id: number) {
  return request.get<Project>(`/api/v1/projects/${id}`)
}

// 创建项目
export function createProject(data: Partial<Project>) {
  return request.post<Project>('/api/v1/projects', data)
}

// 更新项目
export function updateProject(id: number, data: Partial<Project>) {
  return request.put<Project>(`/api/v1/projects/${id}`, data)
}

// 删除项目
export function deleteProject(id: number) {
  return request.delete(`/api/v1/projects/${id}`)
}
