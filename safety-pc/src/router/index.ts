import { createRouter, createWebHistory, type RouteRecordRaw } from 'vue-router'

const routes: RouteRecordRaw[] = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/views/login/LoginView.vue'),
    meta: { title: '登录', requiresAuth: false },
  },
  {
    path: '/',
    component: () => import('@/views/layout/LayoutView.vue'),
    redirect: '/dashboard',
    meta: { requiresAuth: true },
    children: [
      {
        path: 'dashboard',
        name: 'Dashboard',
        component: () => import('@/views/dashboard/DashboardView.vue'),
        meta: { title: '驾驶舱', icon: 'HomeFilled' },
      },
      {
        path: 'system',
        name: 'InspectSystem',
        component: () => import('@/views/system/InspectSystemView.vue'),
        meta: { title: '体系管理', icon: 'List' },
      },
      {
        path: 'project',
        name: 'Project',
        component: () => import('@/views/project/ProjectView.vue'),
        meta: { title: '项目管理', icon: 'OfficeBuilding' },
      },
      {
        path: 'report',
        name: 'Report',
        component: () => import('@/views/report/ReportView.vue'),
        meta: { title: '诊治报告', icon: 'DataAnalysis' },
      },
      {
        path: 'hazard',
        name: 'Hazard',
        component: () => import('@/views/hazard/HazardView.vue'),
        meta: { title: '隐患整改', icon: 'WarningFilled' },
      },
    ],
  },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

// 路由守卫
router.beforeEach((to, _from, next) => {
  // 设置页面标题
  document.title = (to.meta.title as string) ? `${to.meta.title} - 安全管理巡查诊治系统` : '安全管理巡查诊治系统'

  const token = localStorage.getItem('token')

  if (to.meta.requiresAuth !== false && !token) {
    // 需要登录但没有token
    next({ path: '/login', query: { redirect: to.fullPath } })
  } else if (to.path === '/login' && token) {
    // 已登录访问登录页，跳转到首页
    next({ path: '/dashboard' })
  } else {
    next()
  }
})

export default router
