<template>
  <div class="phone-frame">
    <!-- Status Bar -->
    <div class="status-bar">
      <span>{{ currentTime }}</span>
      <div class="status-bar-right">
        <svg width="16" height="12" viewBox="0 0 16 12" fill="currentColor">
          <rect x="0" y="6" width="3" height="6" rx="0.5"/>
          <rect x="4.5" y="4" width="3" height="8" rx="0.5"/>
          <rect x="9" y="1.5" width="3" height="10.5" rx="0.5"/>
          <rect x="13" y="0" width="3" height="12" rx="0.5"/>
        </svg>
        <svg width="16" height="12" viewBox="0 0 16 12" fill="currentColor">
          <path d="M8 2C5.5 2 3.2 3 1.5 4.7L0 3.2C2.1 1.2 4.9 0 8 0s5.9 1.2 8 3.2L14.5 4.7C12.8 3 10.5 2 8 2z"/>
          <path d="M8 5.5c-1.7 0-3.2.7-4.3 1.8L2.2 5.8C3.7 4.3 5.7 3.5 8 3.5s4.3.8 5.8 2.3l-1.5 1.5C11.2 6.2 9.7 5.5 8 5.5z"/>
          <path d="M8 9c-1 0-1.8.4-2.5 1L4 8.5C5.1 7.4 6.5 6.8 8 6.8s2.9.6 4 1.7L10.5 10C9.8 9.4 9 9 8 9z"/>
          <circle cx="8" cy="11.5" r="1"/>
        </svg>
        <svg width="22" height="12" viewBox="0 0 22 12" fill="currentColor">
          <rect x="0" y="1" width="18" height="10" rx="2" stroke="currentColor" stroke-width="1" fill="none"/>
          <rect x="1.5" y="2.5" width="12" height="7" rx="1" fill="#52C41A"/>
          <rect x="19" y="4" width="2" height="4" rx="0.5"/>
        </svg>
      </div>
    </div>

    <!-- Router View -->
    <router-view v-slot="{ Component }">
      <transition name="fade" mode="out-in">
        <component :is="Component" />
      </transition>
    </router-view>

    <!-- Tab Bar -->
    <div class="tab-bar" v-if="showTabBar">
      <div
        class="tab-item"
        :class="{ active: activeTab === 'home' }"
        @click="switchTab('home')"
      >
        <span class="tab-icon">&#127968;</span>
        <span>首页</span>
      </div>
      <div
        class="tab-item"
        :class="{ active: activeTab === 'inspect' }"
        @click="switchTab('inspect')"
      >
        <span class="tab-icon">&#128203;</span>
        <span>巡查</span>
      </div>
      <div
        class="tab-item"
        :class="{ active: activeTab === 'hazard' }"
        @click="switchTab('hazard')"
      >
        <span class="tab-icon">&#9888;&#65039;</span>
        <span>隐患</span>
        <span class="tab-badge" v-if="hazardCount > 0">{{ hazardCount }}</span>
      </div>
      <div
        class="tab-item"
        :class="{ active: activeTab === 'profile' }"
        @click="switchTab('profile')"
      >
        <span class="tab-icon">&#128100;</span>
        <span>我的</span>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'

const router = useRouter()
const route = useRoute()

const currentTime = ref('')
const hazardCount = ref(3)
let timer: number | null = null

const showTabBar = computed(() => {
  const hidePaths = ['/login', '/inspect/', '/hazard-report', '/hazard/', '/completion/', '/prepare/']
  return !hidePaths.some(p => route.path.startsWith(p))
})

const activeTab = computed(() => {
  const path = route.path
  if (path === '/' || path === '') return 'home'
  if (path.startsWith('/inspect')) return 'inspect'
  if (path.startsWith('/hazard')) return 'hazard'
  if (path.startsWith('/profile')) return 'profile'
  return 'home'
})

function updateTime() {
  const now = new Date()
  const h = String(now.getHours()).padStart(2, '0')
  const m = String(now.getMinutes()).padStart(2, '0')
  currentTime.value = `${h}:${m}`
}

function switchTab(tab: string) {
  const routeMap: Record<string, string> = {
    home: '/',
    inspect: '/inspect',
    hazard: '/hazard',
    profile: '/profile',
  }
  router.push(routeMap[tab])
}

onMounted(() => {
  updateTime()
  timer = window.setInterval(updateTime, 30000)
})

onUnmounted(() => {
  if (timer) clearInterval(timer)
})
</script>

<style scoped>
/* Styles are in app.scss */
</style>
