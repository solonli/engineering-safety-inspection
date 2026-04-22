<template>
  <div class="guided-page" v-if="category">
    <div class="page-header">
      <div class="back-btn" @click="$router.back()">&#8592;</div>
      <div class="page-title">{{ category.name }}</div>
    </div>

    <!-- Progress -->
    <div class="progress-section">
      <div class="progress-info">
        <span>检查进度</span>
        <span class="progress-text">{{ checkedCount }}/{{ category.total_items }}</span>
      </div>
      <div class="progress-bar" style="height: 8px;">
        <div
          class="progress-fill"
          :style="{
            width: (checkedCount / category.total_items * 100) + '%',
            background: checkedCount === category.total_items ? '#52C41A' : 'var(--primary)'
          }"
        ></div>
      </div>
    </div>

    <div class="page-content-no-tab">
      <!-- AI Tip -->
      <div class="ai-tip">
        <div class="ai-tip-header">
          <span>&#129302; AI巡查提示</span>
        </div>
        <p class="ai-tip-text">上次巡查发现该分类下有{{ problemCount }}项问题，重点关注：{{ problemItems }}。建议优先检查这些项目的整改情况。</p>
      </div>

      <!-- Check Items -->
      <div class="check-list">
        <div
          class="card check-item-card"
          v-for="item in category.items"
          :key="item.id"
          @click="goCheckItem(item)"
        >
          <div class="check-item-left">
            <span class="status-dot" :class="itemDotClass(item.status)"></span>
            <div class="check-item-info">
              <span class="check-item-name">{{ item.name }}</span>
              <span class="check-item-score">应得分: {{ item.score }}分</span>
            </div>
          </div>
          <div class="check-item-right">
            <span class="check-item-status" :class="itemStatusClass(item.status)">
              {{ itemStatusText(item.status) }}
            </span>
            <span class="check-arrow">&gt;</span>
          </div>
        </div>
      </div>

      <div style="height: 80px;"></div>
    </div>

    <!-- Bottom Quick Actions -->
    <div class="bottom-quick-bar">
      <div class="quick-btn" @click="takePhoto">&#128247;</div>
      <div class="quick-btn" @click="voiceInput">&#127908;</div>
      <div class="quick-btn" @click="goHazardReport">&#9888;&#65039;</div>
      <div class="quick-btn complete-btn" @click="completeCategory">&#10003;</div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { getTaskDetail } from '@/api/inspect'
import type { InspectCategory, CheckItem } from '@/api/inspect'
import { ElMessage } from 'element-plus'

const route = useRoute()
const router = useRouter()
const category = ref<InspectCategory | null>(null)

const checkedCount = computed(() => {
  if (!category.value) return 0
  return category.value.items.filter(i => i.status !== 'unchecked').length
})

const problemCount = computed(() => {
  if (!category.value) return 0
  return category.value.items.filter(i => i.status === 'problem').length
})

const problemItems = computed(() => {
  if (!category.value) return ''
  return category.value.items
    .filter(i => i.status === 'problem')
    .map(i => i.name)
    .join('、') || '无'
})

function itemDotClass(status: string) {
  const map: Record<string, string> = {
    normal: 'dot-green', problem: 'dot-red', skipped: 'dot-yellow', unchecked: 'dot-gray',
  }
  return map[status] || 'dot-gray'
}

function itemStatusClass(status: string) {
  const map: Record<string, string> = {
    normal: 'status-normal', problem: 'status-problem', skipped: 'status-skipped', unchecked: 'status-unchecked',
  }
  return map[status] || 'status-unchecked'
}

function itemStatusText(status: string) {
  const map: Record<string, string> = {
    normal: '正常', problem: '有问题', skipped: '已甩项', unchecked: '待检查',
  }
  return map[status] || '待检查'
}

function goCheckItem(item: CheckItem) {
  const taskId = route.params.taskId
  router.push(`/inspect/${taskId}/item/${item.id}`)
}

function goHazardReport() {
  const taskId = route.params.taskId as string
  router.push(`/hazard-report?taskId=${taskId}`)
}

function takePhoto() {
  ElMessage.info('拍照功能（实际APP中调用相机）')
}

function voiceInput() {
  ElMessage.info('语音输入功能（实际APP中调用语音识别）')
}

function completeCategory() {
  ElMessage.success('分类检查完成')
  router.back()
}

onMounted(async () => {
  const taskId = Number(route.params.taskId)
  const categoryId = Number(route.params.categoryId)
  try {
    const task = await getTaskDetail(taskId)
    category.value = task.categories.find(c => c.id === categoryId) || null
  } catch {
    ElMessage.error('加载失败')
    router.back()
  }
})
</script>

<style scoped lang="scss">
.guided-page {
  display: flex;
  flex-direction: column;
  height: 100%;
  background: var(--bg-page);
}

.progress-section {
  background: #fff;
  padding: 12px 16px;
  flex-shrink: 0;

  .progress-info {
    display: flex;
    justify-content: space-between;
    margin-bottom: 8px;
    font-size: 13px;
    color: var(--text-secondary);

    .progress-text {
      font-weight: 600;
      color: var(--primary);
    }
  }
}

.ai-tip {
  margin: 12px 16px;
  padding: 14px;
  background: linear-gradient(135deg, #FFFBE6, #FFF7CC);
  border-radius: 12px;
  border-left: 4px solid #FAAD14;

  .ai-tip-header {
    font-size: 14px;
    font-weight: 600;
    color: #D48806;
    margin-bottom: 6px;
  }

  .ai-tip-text {
    font-size: 13px;
    color: #8C6A00;
    line-height: 1.6;
  }
}

.check-list {
  padding: 0 16px;
}

.check-item-card {
  cursor: pointer;
  padding: 14px;

  &:active {
    background: #f9f9f9;
  }

  .check-item-left {
    display: flex;
    align-items: center;
    gap: 12px;
    flex: 1;

    .check-item-info {
      display: flex;
      flex-direction: column;
      gap: 4px;

      .check-item-name {
        font-size: 15px;
        font-weight: 500;
        color: var(--text-primary);
      }

      .check-item-score {
        font-size: 12px;
        color: var(--text-hint);
      }
    }
  }

  .check-item-right {
    display: flex;
    align-items: center;
    gap: 8px;

    .check-item-status {
      font-size: 12px;
      padding: 2px 8px;
      border-radius: 4px;

      &.status-normal { background: #F6FFED; color: #389E0D; }
      &.status-problem { background: #FFF1F0; color: #F5222D; }
      &.status-skipped { background: #FFFBE6; color: #D48806; }
      &.status-unchecked { background: #F0F0F0; color: #999; }
    }

    .check-arrow {
      color: #ccc;
      font-size: 16px;
    }
  }
}

.bottom-quick-bar {
  position: absolute;
  bottom: 0;
  left: 0;
  right: 0;
  height: 64px;
  background: #fff;
  display: flex;
  align-items: center;
  justify-content: space-around;
  box-shadow: 0 -2px 8px rgba(0, 0, 0, 0.06);
  z-index: 50;
  padding-bottom: var(--safe-bottom);

  .quick-btn {
    width: 48px;
    height: 48px;
    border-radius: 50%;
    background: #F5F5F5;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 22px;
    cursor: pointer;

    &:active {
      background: #E8E8E8;
      transform: scale(0.95);
    }

    &.complete-btn {
      background: var(--primary);
      color: #fff;
      font-size: 24px;

      &:active {
        background: var(--primary-dark);
      }
    }
  }
}
</style>
