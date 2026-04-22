import request from './index'

export interface Hazard {
  id: number
  description: string
  hazard_level: string // major/minor/general
  project_id: number
  project_name: string
  report_id: number
  status: string // pending/rectifying/reviewing/closed
  rectify_deadline: string
  suggestion: string
  responsible_person?: string
  rectify_photo?: string
  review_photo?: string
  rectify_note?: string
  review_note?: string
  created_at: string
  updated_at: string
}

// 获取隐患列表
export function getHazardList(params?: any) {
  return request.get<{ list: Hazard[]; total: number }>('/api/v1/hazards', params)
}

// 获取隐患详情
export function getHazardDetail(id: number) {
  return request.get<Hazard>(`/api/v1/hazards/${id}`)
}

// 更新隐患状态
export function updateHazardStatus(id: number, data: { status: string; note?: string }) {
  return request.put(`/api/v1/hazards/${id}/status`, data)
}

// 提交整改
export function submitRectification(id: number, data: { note: string; photo?: string }) {
  return request.put(`/api/v1/hazards/${id}/rectify`, data)
}

// 提交复查
export function submitReview(id: number, data: { note: string; photo?: string; passed: boolean }) {
  return request.put(`/api/v1/hazards/${id}/review`, data)
}

// 获取隐患统计
export function getHazardStats() {
  return request.get('/api/v1/hazards/stats')
}
