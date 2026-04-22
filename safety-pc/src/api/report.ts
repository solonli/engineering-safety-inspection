import request from './index'

export interface Report {
  id: number
  project_id: number
  project_name: string
  inspect_date: string
  score: number
  level: string // A/B/C/D
  status: number // 0: 草稿 1: 已发布
  inspector?: string
  summary?: string
  created_at: string
}

export interface ReportDetail {
  report: Report
  items: ReportItem[]
  score_summary: ScoreSummary
}

export interface ReportItem {
  id: number
  category_name: string
  sub_item_name: string
  check_point_name: string
  score: number
  max_score: number
  deduction: number
  problems: string[]
}

export interface ScoreSummary {
  total_score: number
  max_score: number
  percentage: number
  category_scores: { name: string; score: number; max_score: number }[]
}

// 获取报告列表
export function getReportList(params?: any) {
  return request.get<{ list: Report[]; total: number }>('/api/v1/reports', params)
}

// 获取报告详情
export function getReportDetail(id: number) {
  return request.get<ReportDetail>(`/api/v1/reports/${id}`)
}

// 创建报告
export function createReport(data: any) {
  return request.post<Report>('/api/v1/reports', data)
}

// 发布报告
export function publishReport(id: number) {
  return request.put(`/api/v1/reports/${id}/publish`)
}

// 删除报告
export function deleteReport(id: number) {
  return request.delete(`/api/v1/reports/${id}`)
}
