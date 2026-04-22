<template>
  <div class="hazard-page">
    <div class="page-header">
      <div class="page-title">隐患管理</div>
      <div class="header-action" @click="$router.push('/hazard-report')">+ 上报</div>
    </div>

    <div class="page-content-no-tab" style="padding-top: 0;">
      <!-- Status Tabs -->
      <div class="status-tabs">
        <div
          class="status-tab"
          :class="{ active: activeTab === 'pending_rectify' }"
          @click="setTab('pending_rectify')"
        >
          待整改
          <span class="tab-badge" v-if="stats.pending_rectify > 0">{{ stats.pending_rectify }}</span>
        </div>
        <div
          class="status-tab"
          :class="{ active: activeTab === 'rectifying' }"
          @click="setTab('rectifying')"
        >
          整改中
          <span class="tab-badge" v-if="stats.rectifying > 0">{{ stats.rectifying }}</span>
        </div>
        <div
          class="status-tab"
          :class="{ active: activeTab === 'pending_review' }"
          @click="setTab('pending_review')"
        >
          待复查
          <span class="tab-badge" v-if="stats.pending_review > 0">{{ stats.pending_review }}</span>
        </div>
        <div
          class="status-tab"
          :class="{ active: activeTab === 'closed' }"
          @click="setTab('closed')"
        >
          已闭合
        </div>
      </div>

      <!-- Hazard List -->
      <div class="hazard-list" v-if="hazards.length > 0">
        <div
          class="card hazard-card"
          v-for="hazard in hazards"
          :key="hazard.id"
          @click="$router.push(`/hazard/${hazard.id}`)"
        >
          <div class="hazard-top">
            <span class="hazard-desc">{{ hazard.description }}</span>
            <span class="tag" :class="levelClass(hazard.level)">{{ levelText(hazard.level) }}</span>
          </div>
          <div class="hazard-meta">
            <span>&#127970; {{ hazard.project_name }}</span>
            <span>&#128197; {{ hazard.found_date }}</span>
          </div>
          <div class="hazard-bottom">
            <span class="deadline" :class="{ overdue: isOverdue(hazard) }">
              &#9200; 期限: {{ hazard.deadline }}
              <span v-if="isOverdue(hazard)" class="overdue-tag">已逾期</span>
            </span>
            <span class="responsible">&#128100; {{ hazard.responsible_party }}</span>
          </div>
        </div>
      </div>

      <div class="empty-state" v-else>
        <div class="empty-icon">&#9989;</div>
        <div class="empty-text">暂无隐患记录</div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, watch } from 'vue'
import { useRoute } from 'vue-router'
import { getHazardList, getHazardStats } from '@/api/hazard'
import type { Hazard } from '@/api/hazard'

const route = useRoute()
const hazards = ref<Hazard[]>([])
const activeTab = ref('pending_rectify')
const stats = ref({ pending_rectify: 0, rectifying: 0, pending_review: 0, closed: 0 })

function levelClass(level: string) {
  const map: Record<string, string> = {
    major: 'tag-danger', serious: 'tag-warning', general: 'tag-info', minor: 'tag-default',
  }
  return map[level] || 'tag-default'
}

function levelText(level: string) {
  const map: Record<string, string> = {
    major: '重大', serious: '严重', general: '一般', minor: '轻微',
  }
  return map[level] || ''
}

function isOverdue(hazard: Hazard) {
  return new Date(hazard.deadline) < new Date() && hazard.status !== 'closed'
}

async function setTab(tab: string) {
  activeTab.value = tab
  await loadHazards()
}

async function loadHazards() {
  try {
    hazards.value = await getHazardList({ status: activeTab.value })
  } catch {
    hazards.value = []
  }
}

async function loadStats() {
  try {
    stats.value = await getHazardStats()
  } catch {
    // ignore
  }
}

onMounted(() => {
  if (route.query.tab) {
    activeTab.value = route.query.tab as string
  }
  loadHazards()
  loadStats()
})

watch(() => route.query.tab, (val) => {
  if (val) {
    activeTab.value = val as string
    loadHazards()
  }
})
</script>

<style scoped lang="scss">
.hazard-page {
  display: flex;
  flex-direction: column;
  height: 100%;
  background: var(--bg-page);
}

.status-tabs {
  display: flex;
  padding: 12px 12px;
  gap: 6px;
  background: #fff;
  flex-shrink: 0;
  overflow-x: auto;

  .status-tab {
    display: flex;
    align-items: center;
    gap: 4px;
    padding: 6px 14px;
    border-radius: 20px;
    font-size: 13px;
    color: var(--text-secondary);
    background: #F5F5F5;
    cursor: pointer;
    white-space: nowrap;
    transition: all 0.2s;
    flex-shrink: 0;

    &.active {
      background: var(--primary);
      color: #fff;
    }

    &:active { transform: scale(0.96); }

    .tab-badge {
      min-width: 16px;
      height: 16px;
      background: var(--danger);
      color: #fff;
      font-size: 10px;
      border-radius: 8px;
      display: flex;
      align-items: center;
      justify-content: center;
      padding: 0 4px;
    }

    &.active .tab-badge {
      background: rgba(255, 255, 255, 0.3);
    }
  }
}

.hazard-list {
  padding: 0 0 20px;
}

.hazard-card {
  cursor: pointer;

  &:active { background: #f9f9f9; }

  .hazard-top {
    display: flex;
    align-items: flex-start;
    gap: 8px;
    margin-bottom: 10px;

    .hazard-desc {
      font-size: 14px;
      font-weight: 500;
      color: var(--text-primary);
      flex: 1;
      line-height: 1.5;
      display: -webkit-box;
      -webkit-line-clamp: 2;
      -webkit-box-orient: vertical;
      overflow: hidden;
    }
  }

  .hazard-meta {
    display: flex;
    gap: 16px;
    font-size: 12px;
    color: var(--text-hint);
    margin-bottom: 10px;
  }

  .hazard-bottom {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding-top: 10px;
    border-top: 1px solid #F0F0F0;

    .deadline {
      font-size: 13px;
      color: var(--text-secondary);

      &.overdue {
        color: var(--danger);
        font-weight: 500;
      }

      .overdue-tag {
        font-size: 11px;
        background: var(--danger-bg);
        color: var(--danger);
        padding: 1px 6px;
        border-radius: 4px;
        margin-left: 4px;
      }
    }

    .responsible {
      font-size: 12px;
      color: var(--text-hint);
    }
  }
}
</style>
