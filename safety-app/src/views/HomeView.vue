<template>
  <div class="home-page">
    <!-- Header -->
    <div class="home-header">
      <div class="header-content">
        <div class="greeting">
          <h2>{{ greeting }}，{{ userStore.userName }}</h2>
          <p class="date-text">{{ dateStr }}</p>
        </div>
        <div class="header-right">
          <div class="notification-bell" @click="$router.push('/profile')">&#128276;</div>
        </div>
      </div>
    </div>

    <!-- Content -->
    <div class="page-content">
      <!-- Stats Cards -->
      <div class="stats-row">
        <div class="stat-card" @click="$router.push('/inspect')">
          <div class="stat-num" style="color: var(--primary)">{{ stats.pending }}</div>
          <div class="stat-label">待巡查</div>
        </div>
        <div class="stat-card" @click="$router.push('/hazard?tab=pending_rectify')">
          <div class="stat-num" style="color: var(--warning)">{{ stats.rectifying }}</div>
          <div class="stat-label">待整改</div>
        </div>
        <div class="stat-card" @click="$router.push('/hazard?tab=pending_review')">
          <div class="stat-num" style="color: var(--info)">{{ stats.reviewing }}</div>
          <div class="stat-label">待复查</div>
        </div>
        <div class="stat-card">
          <div class="stat-num" style="color: var(--success)">{{ stats.completed }}</div>
          <div class="stat-label">已完成</div>
        </div>
      </div>

      <!-- Quick Actions -->
      <div class="section-title">快捷入口</div>
      <div class="quick-grid">
        <div class="quick-item" @click="$router.push('/inspect')">
          <div class="quick-icon" style="background: #E6F7FF; color: #1890FF;">&#128269;</div>
          <span>开始巡查</span>
        </div>
        <div class="quick-item" @click="$router.push('/hazard-report')">
          <div class="quick-icon" style="background: #FFF1F0; color: #F5222D;">&#9888;</div>
          <span>上报隐患</span>
        </div>
        <div class="quick-item">
          <div class="quick-icon" style="background: #F6FFED; color: #52C41A;">&#129302;</div>
          <span>AI助手</span>
        </div>
        <div class="quick-item">
          <div class="quick-icon" style="background: #FFFBE6; color: #FAAD14;">&#128190;</div>
          <span>离线数据</span>
        </div>
      </div>

      <!-- Todo Tasks -->
      <div class="section-title flex-between">
        <span>待办任务</span>
        <span class="view-all" @click="$router.push('/inspect')">查看全部 &gt;</span>
      </div>
      <div class="card todo-card" v-for="task in recentTasks" :key="task.id" @click="goTask(task)">
        <div class="todo-header">
          <span class="todo-name">{{ task.project_name }}</span>
          <span class="tag" :class="statusClass(task.status)">{{ statusText(task.status) }}</span>
        </div>
        <div class="todo-info">
          <span>&#128197; {{ task.plan_date }}</span>
          <span>&#128209; {{ task.system_type }}</span>
        </div>
      </div>

      <!-- Safety Tip -->
      <div class="safety-tip">
        <div class="tip-icon">&#128161;</div>
        <div class="tip-content">
          <p class="tip-title">安全提示</p>
          <p class="tip-text">今日气温较高，请注意防暑降温，巡查时佩戴好安全防护用品。</p>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import { getTaskList } from '@/api/inspect'
import { getHazardStats } from '@/api/hazard'
import type { InspectTask } from '@/api/inspect'

const router = useRouter()
const userStore = useUserStore()

const recentTasks = ref<InspectTask[]>([])
const stats = ref({ pending: 2, rectifying: 1, reviewing: 1, completed: 2 })

const greeting = computed(() => {
  const h = new Date().getHours()
  if (h < 6) return '凌晨好'
  if (h < 9) return '早上好'
  if (h < 12) return '上午好'
  if (h < 14) return '中午好'
  if (h < 18) return '下午好'
  return '晚上好'
})

const dateStr = computed(() => {
  const now = new Date()
  const days = ['日', '一', '二', '三', '四', '五', '六']
  return `${now.getFullYear()}年${now.getMonth() + 1}月${now.getDate()}日 星期${days[now.getDay()]}`
})

function statusClass(status: string) {
  const map: Record<string, string> = {
    urgent: 'tag-danger',
    in_progress: 'tag-info',
    pending: 'tag-warning',
    completed: 'tag-success',
  }
  return map[status] || 'tag-default'
}

function statusText(status: string) {
  const map: Record<string, string> = {
    urgent: '紧急',
    in_progress: '进行中',
    pending: '待开始',
    completed: '已完成',
  }
  return map[status] || status
}

function goTask(task: InspectTask) {
  if (task.status === 'completed') return
  router.push(`/inspect/${task.id}`)
}

onMounted(async () => {
  userStore.initFromCache()
  try {
    const [tasks, hazardStats] = await Promise.all([
      getTaskList({ filter: 'today' }),
      getHazardStats(),
    ])
    recentTasks.value = tasks.slice(0, 3)
    stats.value = {
      pending: tasks.filter(t => t.status === 'pending' || t.status === 'urgent').length,
      rectifying: hazardStats.pending_rectify + hazardStats.rectifying,
      reviewing: hazardStats.pending_review,
      completed: tasks.filter(t => t.status === 'completed').length,
    }
  } catch {
    recentTasks.value = []
  }
})
</script>

<style scoped lang="scss">
.home-page {
  display: flex;
  flex-direction: column;
  height: 100%;
}

.home-header {
  background: linear-gradient(135deg, var(--primary), var(--primary-light));
  padding: 16px 20px 24px;
  flex-shrink: 0;

  .header-content {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;

    .greeting {
      h2 {
        font-size: 20px;
        font-weight: 600;
        color: #fff;
        margin-bottom: 4px;
      }

      .date-text {
        font-size: 13px;
        color: rgba(255, 255, 255, 0.7);
      }
    }

    .header-right {
      .notification-bell {
        font-size: 24px;
        cursor: pointer;
        padding: 4px;
      }
    }
  }
}

.stats-row {
  display: flex;
  gap: 10px;
  padding: 0 16px;
  margin-top: -12px;
  position: relative;
  z-index: 10;

  .stat-card {
    flex: 1;
    background: #fff;
    border-radius: 12px;
    padding: 14px 8px;
    text-align: center;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
    cursor: pointer;

    &:active {
      transform: scale(0.97);
    }

    .stat-num {
      font-size: 24px;
      font-weight: 700;
      line-height: 1.2;
    }

    .stat-label {
      font-size: 12px;
      color: var(--text-hint);
      margin-top: 4px;
    }
  }
}

.quick-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 12px;
  padding: 0 16px;
  margin-bottom: 8px;

  .quick-item {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 8px;
    cursor: pointer;

    &:active {
      transform: scale(0.95);
    }

    .quick-icon {
      width: 48px;
      height: 48px;
      border-radius: 14px;
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 22px;
    }

    span {
      font-size: 12px;
      color: var(--text-secondary);
    }
  }
}

.view-all {
  font-size: 13px;
  color: var(--primary);
  cursor: pointer;
}

.todo-card {
  cursor: pointer;

  &:active {
    background: #f9f9f9;
  }

  .todo-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 8px;

    .todo-name {
      font-size: 15px;
      font-weight: 600;
      color: var(--text-primary);
      flex: 1;
      margin-right: 8px;
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
    }
  }

  .todo-info {
    display: flex;
    gap: 16px;
    font-size: 12px;
    color: var(--text-hint);
  }
}

.safety-tip {
  display: flex;
  gap: 12px;
  margin: 12px 16px 24px;
  padding: 14px;
  background: linear-gradient(135deg, #FFFBE6, #FFF7CC);
  border-radius: 12px;
  border-left: 4px solid #FAAD14;

  .tip-icon {
    font-size: 20px;
    flex-shrink: 0;
  }

  .tip-content {
    .tip-title {
      font-size: 14px;
      font-weight: 600;
      color: #D48806;
      margin-bottom: 4px;
    }

    .tip-text {
      font-size: 12px;
      color: #8C6A00;
      line-height: 1.5;
    }
  }
}
</style>
