import { requestWithFallback } from './index'

export interface ProblemTemplate {
  id: number
  name: string
  level: 'major' | 'serious' | 'general' | 'minor'
  description: string
  deduction: number
  rectification_suggestion: string
  deadline_days: number
  category: string
}

const mockTemplates: ProblemTemplate[] = [
  {
    id: 1,
    name: '未编制专项施工方案',
    level: 'serious',
    description: '施工组织设计中缺少专项安全施工方案，未按规定编制专项方案或方案未经审批',
    deduction: 8,
    rectification_suggestion: '立即编制专项施工方案，经企业技术负责人审批后实施。方案应包含施工工艺、安全措施、应急预案等内容。',
    deadline_days: 7,
    category: '安全管理',
  },
  {
    id: 2,
    name: '安全交底不到位',
    level: 'general',
    description: '分部分项工程施工前未进行安全技术交底，或交底内容不完整、未签字确认',
    deduction: 5,
    rectification_suggestion: '补全安全技术交底记录，确保交底到每个作业人员并签字确认。交底内容应包含施工工艺、危险源、安全措施。',
    deadline_days: 3,
    category: '安全管理',
  },
  {
    id: 3,
    name: '安全教育培训缺失',
    level: 'serious',
    description: '新进场工人未进行三级安全教育，或教育时间不足、内容不规范',
    deduction: 8,
    rectification_suggestion: '立即组织三级安全教育培训，公司级不少于15学时，项目级不少于15学时，班组级不少于20学时。考试合格后方可上岗。',
    deadline_days: 5,
    category: '安全管理',
  },
  {
    id: 4,
    name: '连墙件设置不规范',
    level: 'major',
    description: '脚手架连墙件设置间距超过规范允许值，或使用柔性连墙件代替刚性连墙件',
    deduction: 8,
    rectification_suggestion: '按照JGJ130-2011要求，连墙件应按两步三跨设置，必须采用刚性连墙件，严禁使用柔性连墙件。',
    deadline_days: 3,
    category: '脚手架',
  },
  {
    id: 5,
    name: '安全网破损或缺失',
    level: 'general',
    description: '脚手架外侧安全网存在破损、孔洞或未张挂严密',
    deduction: 6,
    rectification_suggestion: '立即更换破损安全网，确保安全网张挂严密，绑扎牢固，网与网之间拼接严密。',
    deadline_days: 2,
    category: '脚手架',
  },
  {
    id: 6,
    name: '临边防护缺失',
    level: 'major',
    description: '基坑、楼层、屋面等临边部位未设置防护栏杆或防护设施不符合规范',
    deduction: 8,
    rectification_suggestion: '设置不低于1.2m的防护栏杆，底部设置18cm挡脚板，防护设施应牢固可靠。',
    deadline_days: 2,
    category: '基坑工程',
  },
  {
    id: 7,
    name: '基坑支护变形超标',
    level: 'major',
    description: '基坑支护结构变形超过设计允许值或监测报警值',
    deduction: 10,
    rectification_suggestion: '立即停止基坑作业，启动应急预案。组织专家论证，制定加固方案，加强监测频率。',
    deadline_days: 1,
    category: '基坑工程',
  },
  {
    id: 8,
    name: '施工场地不整洁',
    level: 'minor',
    description: '施工现场材料堆放混乱，建筑垃圾未及时清理，道路不畅通',
    deduction: 4,
    rectification_suggestion: '立即清理施工现场，材料分类堆放整齐，建筑垃圾及时清运，保持道路畅通。',
    deadline_days: 2,
    category: '文明施工',
  },
  {
    id: 9,
    name: '临时用电不规范',
    level: 'serious',
    description: '施工现场临时用电未采用TN-S系统，或未实行"一机一闸一漏一箱"制度',
    deduction: 8,
    rectification_suggestion: '按JGJ46-2005规范要求整改临时用电系统，确保TN-S接零保护系统正常运行，实行三级配电两级保护。',
    deadline_days: 3,
    category: '安全管理',
  },
  {
    id: 10,
    name: '消防设施不完善',
    level: 'serious',
    description: '施工现场消防设施配备不足，灭火器过期或失效，消防通道不畅通',
    deduction: 8,
    rectification_suggestion: '配齐消防设施和器材，更换过期灭火器，清理消防通道，设置消防标志。',
    deadline_days: 3,
    category: '文明施工',
  },
]

export function getTemplatesByCategory(categoryId: number): Promise<ProblemTemplate[]> {
  const categoryMap: Record<number, string> = {
    1: '安全管理',
    2: '文明施工',
    3: '脚手架',
    4: '基坑工程',
  }
  const category = categoryMap[categoryId] || '安全管理'
  const filtered = mockTemplates.filter(t => t.category === category)
  return requestWithFallback(
    { url: `/templates/category/${categoryId}`, method: 'get' },
    filtered.length > 0 ? filtered : mockTemplates.slice(0, 3)
  )
}

export function getAllTemplates(): Promise<ProblemTemplate[]> {
  return requestWithFallback(
    { url: '/templates', method: 'get' },
    mockTemplates
  )
}

export function submitHazard(data: any): Promise<any> {
  return requestWithFallback(
    { url: '/hazards', method: 'post', data },
    { success: true, hazard_id: Date.now() }
  )
}
