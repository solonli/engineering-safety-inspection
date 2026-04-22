import request from './index'

// 体系接口
export interface InspectSystem {
  id: number
  name: string
  version: string
  status: number // 0: 草稿 1: 已发布 2: 已停用
  description?: string
  check_item_count: number
  total_score: number
  created_at: string
  updated_at: string
}

export interface CheckCategory {
  id: number
  system_id: number
  name: string
  score: number
  sort_order: number
  children?: CheckSubItem[]
}

export interface CheckSubItem {
  id: number
  category_id: number
  name: string
  score: number
  sort_order: number
  children?: CheckPoint[]
}

export interface CheckPoint {
  id: number
  sub_item_id: number
  name: string
  score: number
  sort_order: number
  templates?: ProblemTemplate[]
}

export interface ProblemTemplate {
  id: number
  check_point_id: number
  description: string
  hazard_level: string // major/minor/general
  deduction: number
  suggestion: string
  rectify_period: number // days
  regulation?: string
  responsible_party?: string
}

export interface WeightConfig {
  id: number
  system_id: number
  role: string
  self_weight: number
  peer_weight: number
  supervisor_weight: number
  other_weight: number
}

// 获取体系列表
export function getSystemList(params?: any) {
  return request.get<InspectSystem[]>('/api/v1/inspect/systems', params)
}

// 获取体系详情
export function getSystemDetail(id: number) {
  return request.get<InspectSystem>(`/api/v1/inspect/systems/${id}`)
}

// 创建体系
export function createSystem(data: Partial<InspectSystem>) {
  return request.post<InspectSystem>('/api/v1/inspect/systems', data)
}

// 更新体系
export function updateSystem(id: number, data: Partial<InspectSystem>) {
  return request.put<InspectSystem>(`/api/v1/inspect/systems/${id}`, data)
}

// 删除体系
export function deleteSystem(id: number) {
  return request.delete(`/api/v1/inspect/systems/${id}`)
}

// 获取检查项树
export function getCheckTree(systemId: number) {
  return request.get<CheckCategory[]>(`/api/v1/inspect/systems/${systemId}/tree`)
}

// 创建检查分类
export function createCategory(data: Partial<CheckCategory>) {
  return request.post<CheckCategory>('/api/v1/inspect/categories', data)
}

// 更新检查分类
export function updateCategory(id: number, data: Partial<CheckCategory>) {
  return request.put<CheckCategory>(`/api/v1/inspect/categories/${id}`, data)
}

// 删除检查分类
export function deleteCategory(id: number) {
  return request.delete(`/api/v1/inspect/categories/${id}`)
}

// 创建检查子项
export function createSubItem(data: Partial<CheckSubItem>) {
  return request.post<CheckSubItem>('/api/v1/inspect/sub-items', data)
}

// 更新检查子项
export function updateSubItem(id: number, data: Partial<CheckSubItem>) {
  return request.put<CheckSubItem>(`/api/v1/inspect/sub-items/${id}`, data)
}

// 删除检查子项
export function deleteSubItem(id: number) {
  return request.delete(`/api/v1/inspect/sub-items/${id}`)
}

// 创建检查点
export function createCheckPoint(data: Partial<CheckPoint>) {
  return request.post<CheckPoint>('/api/v1/inspect/check-points', data)
}

// 更新检查点
export function updateCheckPoint(id: number, data: Partial<CheckPoint>) {
  return request.put<CheckPoint>(`/api/v1/inspect/check-points/${id}`, data)
}

// 删除检查点
export function deleteCheckPoint(id: number) {
  return request.delete(`/api/v1/inspect/check-points/${id}`)
}

// 问题模板CRUD
export function getTemplates(checkPointId: number) {
  return request.get<ProblemTemplate[]>(`/api/v1/inspect/check-points/${checkPointId}/templates`)
}

export function createTemplate(data: Partial<ProblemTemplate>) {
  return request.post<ProblemTemplate>('/api/v1/inspect/templates', data)
}

export function updateTemplate(id: number, data: Partial<ProblemTemplate>) {
  return request.put<ProblemTemplate>(`/api/v1/inspect/templates/${id}`, data)
}

export function deleteTemplate(id: number) {
  return request.delete(`/api/v1/inspect/templates/${id}`)
}

// 权重配置
export function getWeightConfigs(systemId: number) {
  return request.get<WeightConfig[]>(`/api/v1/inspect/systems/${systemId}/weights`)
}

export function updateWeightConfig(id: number, data: Partial<WeightConfig>) {
  return request.put<WeightConfig>(`/api/v1/inspect/weights/${id}`, data)
}
