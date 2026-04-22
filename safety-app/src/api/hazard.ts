import { requestWithFallback } from './index'

export interface Hazard {
  id: number
  description: string
  level: 'major' | 'serious' | 'general' | 'minor'
  project_name: string
  found_date: string
  deadline: string
  responsible_party: string
  status: 'pending_rectify' | 'rectifying' | 'pending_review' | 'closed'
  source_item?: string
  category?: string
  photos?: string[]
  rectification_suggestion?: string
  ai_solution?: string
  deduction?: number
}

const mockHazards: Hazard[] = [
  {
    id: 1,
    description: '施工组织设计中缺少专项安全施工方案，未按规定编制深基坑支护专项方案',
    level: 'serious',
    project_name: '万科城市花园A区',
    found_date: '2026-04-21',
    deadline: '2026-04-28',
    responsible_party: '项目部技术科',
    status: 'pending_rectify',
    source_item: '施工组织设计',
    category: '安全管理',
    photos: [],
    rectification_suggestion: '立即编制深基坑支护专项施工方案，经审批后实施。方案应包含支护结构设计、施工工艺、监测方案、应急预案等内容。',
    ai_solution: '建议参考JGJ120-99《建筑基坑支护技术规程》编制专项方案。重点关注：1) 基坑支护结构选型应结合地质条件；2) 应制定详细的变形监测方案；3) 应编制应急预案并组织演练。',
    deduction: 8,
  },
  {
    id: 2,
    description: '脚手架连墙件设置不符合规范要求，部分连墙件间距超过规范允许值',
    level: 'major',
    project_name: '万科城市花园A区',
    found_date: '2026-04-21',
    deadline: '2026-04-25',
    responsible_party: '外架班组',
    status: 'rectifying',
    source_item: '连墙件设置',
    category: '脚手架',
    photos: [],
    rectification_suggestion: '按照JGJ130-2011要求，连墙件应按两步三跨设置，必须采用刚性连墙件，严禁使用柔性连墙件。',
    ai_solution: '连墙件整改建议：1) 补设缺失的连墙件，确保间距符合"两步三跨"要求；2) 将柔性连墙件全部更换为刚性连墙件；3) 连墙件应与建筑结构可靠连接；4) 整改完成后应进行验收。',
    deduction: 8,
  },
  {
    id: 3,
    description: '基坑周边未设置有效的临边防护设施，防护栏杆高度不足',
    level: 'serious',
    project_name: '绿地国际花都',
    found_date: '2026-04-20',
    deadline: '2026-04-23',
    responsible_party: '基坑班组',
    status: 'pending_review',
    source_item: '临边防护',
    category: '基坑工程',
    photos: [],
    rectification_suggestion: '基坑周边应设置不低于1.2m的防护栏杆，并设置挡脚板，夜间应设置警示灯。',
    ai_solution: '临边防护整改方案：1) 防护栏杆上杆高度1.2m，下杆高度0.6m；2) 栏杆柱固定应牢固，间距不大于2m；3) 设置18cm高的挡脚板；4) 夜间设置红色警示灯；5) 悬挂"当心坠落"安全标志。',
    deduction: 6,
  },
  {
    id: 4,
    description: '施工现场临时用电线路老化，部分电缆破损未及时更换',
    level: 'general',
    project_name: '绿地国际花都',
    found_date: '2026-04-19',
    deadline: '2026-04-26',
    responsible_party: '机电班组',
    status: 'closed',
    source_item: '临时用电',
    category: '安全管理',
    photos: [],
    rectification_suggestion: '全面检查临时用电线路，更换老化破损电缆，确保TN-S接零保护系统正常运行。',
    ai_solution: '临时用电整改已完成，建议：1) 建立定期巡检制度；2) 每月进行绝缘电阻测试；3) 配电箱应上锁管理。',
    deduction: 5,
  },
  {
    id: 5,
    description: '安全网张挂不严密，存在多处孔洞和破损',
    level: 'general',
    project_name: '万科城市花园A区',
    found_date: '2026-04-18',
    deadline: '2026-04-22',
    responsible_party: '外架班组',
    status: 'closed',
    source_item: '安全网',
    category: '脚手架',
    photos: [],
    rectification_suggestion: '更换破损安全网，确保安全网张挂严密，绑扎牢固。',
    ai_solution: '安全网整改已完成，建议定期检查安全网完好性。',
    deduction: 6,
  },
]

export function getHazardList(params?: { status?: string }): Promise<Hazard[]> {
  let filtered = [...mockHazards]
  if (params?.status) {
    filtered = filtered.filter(h => h.status === params.status)
  }
  return requestWithFallback(
    { url: '/hazards', method: 'get', params },
    filtered
  )
}

export function getHazardDetail(id: number): Promise<Hazard> {
  const hazard = mockHazards.find(h => h.id === id) || mockHazards[0]
  return requestWithFallback(
    { url: `/hazards/${id}`, method: 'get' },
    hazard
  )
}

export function getHazardStats(): Promise<{ pending_rectify: number; rectifying: number; pending_review: number; closed: number }> {
  return requestWithFallback(
    { url: '/hazards/stats', method: 'get' },
    {
      pending_rectify: mockHazards.filter(h => h.status === 'pending_rectify').length,
      rectifying: mockHazards.filter(h => h.status === 'rectifying').length,
      pending_review: mockHazards.filter(h => h.status === 'pending_review').length,
      closed: mockHazards.filter(h => h.status === 'closed').length,
    }
  )
}
