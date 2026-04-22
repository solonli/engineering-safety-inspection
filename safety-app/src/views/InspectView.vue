<template>
  <div class="inspect-page">
    <div class="page-header">
      <div class="page-title">巡查任务</div>
      <div class="header-action" @click="syncData">
        <span v-if="syncing">&#8635; 同步中</span>
        <span v-else>&#8635; 同步</span>
      </div>
    </div>

    <div class="page-content-no-tab" style="padding-top: 0;">
      <!-- Filter Tabs -->
      <div class="filter-tabs">
        <div
          class="filter-tab"
          :class="{ active: filter === 'today' }"
          @click="setFilter('today')"
        >今日</div>
        <div
          class="filter-tab"
          :class="{ active: filter === 'week' }"
          @click="setFilter('week')"
        >本周</div>
        <div
          class="filter-tab"
          :class="{ active: filter === 'all' }"
          @click="setFilter('all')"
        >全部</div>
      </div>

      <!-- Task List -->
      <div class="task-list" v-if="tasks.length > 0">
        <div
          class="task-card card"
          v-for="task in tasks"
          :key="task.id"
          @click="goDetail(task)"
        >
          <div class="task-top">
            <span class="task-name">{{ task.project_name }}</span>
            <span class="tag" :class="statusClass(task.status)">{{ statusText(task.status) }}</span>
          </div>
          <div class="task-meta">
            <div class="meta-item">
              <span class="meta-icon">&#128197;</span>
              <span>计划日期: {{ task.plan_date }}</span>
            </div>
            <div class="meta-item">
              <span class="meta-icon">&#128209;</span>
              <span>体系类型: {{ task.system_type }}</span>
            </div>
            <div class="meta-item" v-if="task.last_score > 0">
              <span class="meta-icon">&#11088;</span>
              <span>上次评分: <b :style="{ color: scoreColor(task.last_score) }">{{ task.last_score }}</b> 分</span>
            </div>
          </div>
          <div class="task-bottom">
            <span class="inspector">&#128100; {{ task.inspector }}</span>
            <span class="go-btn" v-if="task.status !== 'completed'">进入巡查 &gt;</span>
          </div>
        </div>
      </div>

      <div class="empty-state" v-else>
        <div class="empty-icon">&#128203;</div>
        <div class="empty-text">暂无巡查任务</div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { getTaskList } from '@/api/inspect'
import type { InspectTask } from '@/api/inspect'

const router = useRouter()
const tasks = ref<InspectTask[]>([])
const filter = ref('today')
const syncing = ref(false)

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

function scoreColor(score: number) {
  if (score >= 90) return '#52C41A'
  if (score >= 75) return '#1890FF'
  if (score >= 60) return '#FAAD14'
  return '#F5222D'
}

function goDetail(task: InspectTask) {
  if (task.status === 'completed') return
  router.push(`/inspect/${task.id}`)
}

async function setFilter(f: string) {
  filter.value = f
  await loadTasks()
}

async function loadTasks() {
  try {
    tasks.value = await getTaskList({ filter: filter.value })
  } catch {
    tasks.value = []
  }
}

async function syncData() {
  syncing.value = true
  await loadTasks()
  setTimeout(() => { syncing.value = false }, 1000)
}

onMounted(() => {
  loadTasks()
})
</script>

<style scoped lang="scss">
.inspect-page {
  display: flex;
  flex-direction: column;
  height: 100%;
  background: var(--bg-page);
}

.filter-tabs {
  display: flex;
  padding: 12px 16px;
  gap: 8px;
  background: #fff;
  flex-shrink: 0;

  .filter-tab {
    padding: 6px 20px;
    border-radius: 20px;
    font-size: 14px;
    color: var(--text-secondary);
    background: #F5F5F5;
    cursor: pointer;
    transition: all 0.2s;

    &.active {
      background: var(--primary);
      color: #fff;
    }

    &:active {
      transform: scale(0.96);
    }
  }
}

.task-list {
  padding-bottom: 20px;
}

.task-card {
  cursor: pointer;

  &:active {
    background: #f9f9f9;
  }

  .task-top {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 12px;

    .task-name {
      font-size: 16px;
      font-weight: 600;
      color: var(--text-primary);
      flex: 1;
      margin-right: 8px;
    }
  }

  .task-meta {
    .meta-item {
      display: flex;
      align-items: center;
      gap: 6px;
      font-size: 13px;
      color: var(--text-secondary);
      margin-bottom: 6px;

      .meta-icon {
        font-size: 14px;
      }
    }
  }

  .task-bottom {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-top: 12px;
    padding-top: 12px;
    border-top: 1px solid #F0F0F0;

    .inspector {
      font-size: 13px;
      color: var(--text-hint);
    }

    .go-btn {
      font-size: 14px;
      color: var(--primary);
      font-weight: 500;
    }
  }
}
</style>
