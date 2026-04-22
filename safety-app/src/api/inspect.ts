import { requestWithFallback } from './index'

export interface InspectTask {
  id: number
  project_name: string
  status: 'urgent' | 'in_progress' | 'pending' | 'completed'
  plan_date: string
  system_type: string
  last_score: number
  inspector: string
  categories: InspectCategory[]
  hazards_found: number
}

export interface InspectCategory {
  id: number
  name: string
  total_items: number
  checked_items: number
  items: CheckItem[]
}

export interface CheckItem {
  id: number
  name: string
  score: number
  status: 'normal' | 'problem' | 'skipped' | 'unchecked'
  category_id: number
  regulation?: string
}

const mockTasks: InspectTask[] = [
  {
    id: 1,
    project_name: '万科城市花园A区',
    status: 'in_progress',
    plan_date: '2026-04-21',
    system_type: '建筑施工安全',
    last_score: 82,
    inspector: '张安全',
    hazards_found: 2,
    categories: [
      {
        id: 1,
        name: '安全管理',
        total_items: 8,
        checked_items: 5,
        items: [
          { id: 101, name: '安全生产责任制', score: 10, status: 'normal', category_id: 1, regulation: '《建筑施工安全检查标准》JGJ59-2011 第3.1.1条' },
          { id: 102, name: '安全目标管理', score: 8, status: 'normal', category_id: 1, regulation: 'JGJ59-2011 第3.1.2条' },
          { id: 103, name: '施工组织设计', score: 8, status: 'problem', category_id: 1, regulation: 'JGJ59-2011 第3.1.3条' },
          { id: 104, name: '安全检查制度', score: 8, status: 'normal', category_id: 1, regulation: 'JGJ59-2011 第3.1.4条' },
          { id: 105, name: '安全教育', score: 8, status: 'normal', category_id: 1, regulation: 'JGJ59-2011 第3.1.5条' },
          { id: 106, name: '应急救援预案', score: 8, status: 'unchecked', category_id: 1, regulation: 'JGJ59-2011 第3.1.6条' },
          { id: 107, name: '特种作业管理', score: 8, status: 'unchecked', category_id: 1, regulation: 'JGJ59-2011 第3.1.7条' },
          { id: 108, name: '安全标志', score: 5, status: 'unchecked', category_id: 1, regulation: 'JGJ59-2011 第3.1.8条' },
        ],
      },
      {
        id: 2,
        name: '文明施工',
        total_items: 6,
        checked_items: 3,
        items: [
          { id: 201, name: '现场围挡', score: 6, status: 'normal', category_id: 2, regulation: 'JGJ59-2011 第3.2.1条' },
          { id: 202, name: '封闭管理', score: 6, status: 'normal', category_id: 2, regulation: 'JGJ59-2011 第3.2.2条' },
          { id: 203, name: '施工场地', score: 6, status: 'normal', category_id: 2, regulation: 'JGJ59-2011 第3.2.3条' },
          { id: 204, name: '材料堆放', score: 6, status: 'unchecked', category_id: 2, regulation: 'JGJ59-2011 第3.2.4条' },
          { id: 205, name: '现场住宿', score: 6, status: 'unchecked', category_id: 2, regulation: 'JGJ59-2011 第3.2.5条' },
          { id: 206, name: '现场防火', score: 6, status: 'unchecked', category_id: 2, regulation: 'JGJ59-2011 第3.2.6条' },
        ],
      },
      {
        id: 3,
        name: '脚手架',
        total_items: 7,
        checked_items: 2,
        items: [
          { id: 301, name: '脚手架搭设', score: 10, status: 'normal', category_id: 3, regulation: 'JGJ59-2011 第3.3.1条' },
          { id: 302, name: '连墙件设置', score: 8, status: 'problem', category_id: 3, regulation: 'JGJ59-2011 第3.3.2条' },
          { id: 303, name: '脚手板铺设', score: 6, status: 'unchecked', category_id: 3, regulation: 'JGJ59-2011 第3.3.3条' },
          { id: 304, name: '防护栏杆', score: 6, status: 'unchecked', category_id: 3, regulation: 'JGJ59-2011 第3.3.4条' },
          { id: 305, name: '安全网', score: 6, status: 'unchecked', category_id: 3, regulation: 'JGJ59-2011 第3.3.5条' },
          { id: 306, name: '卸料平台', score: 6, status: 'unchecked', category_id: 3, regulation: 'JGJ59-2011 第3.3.6条' },
          { id: 307, name: '通道防护', score: 5, status: 'unchecked', category_id: 3, regulation: 'JGJ59-2011 第3.3.7条' },
        ],
      },
      {
        id: 4,
        name: '基坑工程',
        total_items: 6,
        checked_items: 1,
        items: [
          { id: 401, name: '基坑支护', score: 10, status: 'normal', category_id: 4, regulation: 'JGJ59-2011 第3.4.1条' },
          { id: 402, name: '降排水措施', score: 8, status: 'unchecked', category_id: 4, regulation: 'JGJ59-2011 第3.4.2条' },
          { id: 403, name: '基坑监测', score: 8, status: 'unchecked', category_id: 4, regulation: 'JGJ59-2011 第3.4.3条' },
          { id: 404, name: '边坡防护', score: 6, status: 'unchecked', category_id: 4, regulation: 'JGJ59-2011 第3.4.4条' },
          { id: 405, name: '临边防护', score: 6, status: 'unchecked', category_id: 4, regulation: 'JGJ59-2011 第3.4.5条' },
          { id: 406, name: '安全通道', score: 5, status: 'unchecked', category_id: 4, regulation: 'JGJ59-2011 第3.4.6条' },
        ],
      },
    ],
  },
  {
    id: 2,
    project_name: '碧桂园凤凰城二期',
    status: 'pending',
    plan_date: '2026-04-22',
    system_type: '建筑施工安全',
    last_score: 0,
    inspector: '张安全',
    hazards_found: 0,
    categories: [],
  },
  {
    id: 3,
    project_name: '绿地国际花都',
    status: 'urgent',
    plan_date: '2026-04-21',
    system_type: '市政工程安全',
    last_score: 68,
    inspector: '张安全',
    hazards_found: 5,
    categories: [],
  },
  {
    id: 4,
    project_name: '保利天悦花园',
    status: 'completed',
    plan_date: '2026-04-19',
    system_type: '建筑施工安全',
    last_score: 91,
    inspector: '张安全',
    hazards_found: 1,
    categories: [],
  },
  {
    id: 5,
    project_name: '中海锦城花园',
    status: 'completed',
    plan_date: '2026-04-18',
    system_type: '建筑施工安全',
    last_score: 88,
    inspector: '李安全',
    hazards_found: 2,
    categories: [],
  },
]

export function getTaskList(params?: { filter?: string }): Promise<InspectTask[]> {
  let filtered = [...mockTasks]
  if (params?.filter === 'today') {
    filtered = filtered.filter(t => t.plan_date === '2026-04-21')
  } else if (params?.filter === 'week') {
    filtered = filtered.filter(t => t.plan_date >= '2026-04-19')
  }
  return requestWithFallback(
    { url: '/inspections/tasks', method: 'get', params },
    filtered
  )
}

export function getTaskDetail(id: number): Promise<InspectTask> {
  const task = mockTasks.find(t => t.id === id) || mockTasks[0]
  return requestWithFallback(
    { url: `/inspections/tasks/${id}`, method: 'get' },
    task
  )
}

export function updateCheckItemStatus(taskId: number, itemId: number, status: string, deduction?: number): Promise<any> {
  return requestWithFallback(
    { url: `/inspections/tasks/${taskId}/items/${itemId}`, method: 'put', data: { status, deduction } },
    { success: true }
  )
}

export function submitInspection(taskId: number): Promise<any> {
  return requestWithFallback(
    { url: `/inspections/tasks/${taskId}/submit`, method: 'post' },
    { success: true, score: 82, grade: '合格' }
  )
}
