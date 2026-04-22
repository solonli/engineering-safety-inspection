import { createRouter, createWebHistory } from 'vue-router'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: '/login',
      name: 'Login',
      component: () => import('@/views/LoginView.vue'),
      meta: { requiresAuth: false },
    },
    {
      path: '/',
      component: () => import('@/components/AppLayout.vue'),
      meta: { requiresAuth: true },
      children: [
        {
          path: '',
          name: 'Home',
          component: () => import('@/views/HomeView.vue'),
        },
        {
          path: 'inspect',
          name: 'Inspect',
          component: () => import('@/views/InspectView.vue'),
        },
        {
          path: 'hazard',
          name: 'Hazard',
          component: () => import('@/views/HazardView.vue'),
        },
        {
          path: 'profile',
          name: 'Profile',
          component: () => import('@/views/ProfileView.vue'),
        },
      ],
    },
    {
      path: '/inspect/:id',
      name: 'InspectDetail',
      component: () => import('@/views/InspectDetailView.vue'),
      meta: { requiresAuth: true },
    },
    {
      path: '/inspect/:taskId/category/:categoryId',
      name: 'GuidedCheck',
      component: () => import('@/views/GuidedCheckView.vue'),
      meta: { requiresAuth: true },
    },
    {
      path: '/inspect/:taskId/item/:itemId',
      name: 'CheckItem',
      component: () => import('@/views/CheckItemView.vue'),
      meta: { requiresAuth: true },
    },
    {
      path: '/hazard-report',
      name: 'HazardReport',
      component: () => import('@/views/HazardReportView.vue'),
      meta: { requiresAuth: true },
    },
    {
      path: '/hazard/:id',
      name: 'HazardDetail',
      component: () => import('@/views/HazardDetailView.vue'),
      meta: { requiresAuth: true },
    },
    {
      path: '/hazard/:id/review',
      name: 'Review',
      component: () => import('@/views/ReviewView.vue'),
      meta: { requiresAuth: true },
    },
    {
      path: '/completion/:taskId',
      name: 'Completion',
      component: () => import('@/views/CompletionView.vue'),
      meta: { requiresAuth: true },
    },
    {
      path: '/prepare/:taskId',
      name: 'Prepare',
      component: () => import('@/views/PrepareView.vue'),
      meta: { requiresAuth: true },
    },
  ],
})

router.beforeEach((to, _from, next) => {
  const token = localStorage.getItem('token')
  if (to.meta.requiresAuth !== false && !token) {
    next('/login')
  } else {
    next()
  }
})

export default router
