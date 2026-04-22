<template>
  <div class="detail-page" v-if="task">
    <div class="page-header">
      <div class="back-btn" @click="$router.back()">&#8592;</div>
      <div class="page-title">巡查详情</div>
    </div>

    <div class="page-content-no-tab">
      <!-- Project Info -->
      <div class="card info-card">
        <div class="info-row">
          <span class="info-label">项目名称</span>
          <span class="info-value">{{ task.project_name }}</span>
        </div>
        <div class="info-row">
          <span class="info-label">巡查类型</span>
          <span class="info-value">{{ task.system_type }}</span>
        </div>
        <div class="info-row">
          <span class="info-label">计划日期</span>
          <span class="info-value">{{ task.plan_date }}</span>
        </div>
        <div class="info-row">
          <span class="info-label">巡查人员</span>
          <span class="info-value">{{ task.inspector }}</span>
        </div>
        <div class="info-row">
          <span class="info-label">当前状态</span>
          <span class="tag" :class="statusClass(task.status)">{{ statusText(task.status) }}</span>
        </div>
      </div>

      <!-- Categories -->
      <div class="section-title">检查分类</div>
      <div class="category-list">
        <div
          class="card category-card"
          v-for="cat in task.categories"
          :key="cat.id"
          @click="goCategory(cat)"
        >
          <div class="cat-header">
            <span class="cat-name">{{ cat.name }}</span>
            <span class="cat-progress">{{ cat.checked_items }}/{{ cat.total_items }}</span>
          </div>
          <div class="progress-bar">
            <div
              class="progress-fill"
              :style="{
                width: (cat.checked_items / cat.total_items * 100) + '%',
                background: cat.checked_items === cat.total_items ? '#52C41A' : 'var(--primary)'
              }"
            ></div>
          </div>
          <div class="cat-items-preview">
            <span
              class="status-dot"
              :class="itemStatusDot(item.status)"
              v-for="item in cat.items.slice(0, 5)"
              :key="item.id"
            ></span>
            <span v-if="cat.items.length > 5" class="more-dots">...</span>
          </div>
        </div>
      </div>

      <!-- Hazard Stats -->
      <div class="card hazard-stats" v-if="task.hazards_found > 0">
        <div class="hazard-header">
          <span>&#9888;&#65039; 已发现隐患</span>
          <span class="hazard-count">{{ task.hazards_found }} 项</span>
        </div>
      </div>

      <!-- Spacer for bottom buttons -->
      <div style="height: 80px;"></div>
    </div>

    <!-- Bottom Actions -->
    <div class="bottom-action-bar">
      <button class="btn btn-danger" @click="goHazardReport">上报隐患</button>
      <button class="btn btn-primary" @click="submitReport">提交巡查报告</button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { getTaskDetail, submitInspection } from '@/api/inspect'
import type { InspectTask, InspectCategory } from '@/api/inspect'
import { ElMessage, ElMessageBox } from 'element-plus'

const route = useRoute()
const router = useRouter()
const task = ref<InspectTask | null>(null)

function statusClass(status: string) {
  const map: Record<string, string> = {
    urgent: 'tag-danger', in_progress: 'tag-info', pending: 'tag-warning', completed: 'tag-success',
  }
  return map[status] || 'tag-default'
}

function statusText(status: string) {
  const map: Record<string, string> = {
    urgent: '紧急', in_progress: '进行中', pending: '待开始', completed: '已完成',
  }
  return map[status] || status
}

function itemStatusDot(status: string) {
  const map: Record<string, string> = {
    normal: 'dot-green', problem: 'dot-red', skipped: 'dot-yellow', unchecked: 'dot-gray',
  }
  return map[status] || 'dot-gray'
}

function goCategory(cat: InspectCategory) {
  const taskId = route.params.id
  router.push(`/inspect/${taskId}/category/${cat.id}`)
}

function goHazardReport() {
  const taskId = route.params.id as string
  router.push(`/hazard-report?taskId=${taskId}`)
}

async function submitReport() {
  try {
    await ElMessageBox.confirm('确认提交巡查报告？提交后不可修改。', '提交确认', {
      confirmButtonText: '确认提交',
      cancelButtonText: '再检查一下',
      type: 'warning',
    })
    const taskId = Number(route.params.id)
    const res = await submitInspection(taskId)
    ElMessage.success('报告提交成功！')
    router.push(`/completion/${taskId}`)
  } catch {
    // cancelled
  }
}

onMounted(async () => {
  const id = Number(route.params.id)
  try {
    task.value = await getTaskDetail(id)
  } catch {
    ElMessage.error('加载失败')
    router.back()
  }
})
</script>

<style scoped lang="scss">
.detail-page {
  display: flex;
  flex-direction: column;
  height: 100%;
  background: var(--bg-page);
}

.info-card {
  .info-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 10px 0;
    border-bottom: 1px solid #F5F5F5;

    &:last-child {
      border-bottom: none;
    }

    .info-label {
      font-size: 14px;
      color: var(--text-hint);
    }

    .info-value {
      font-size: 14px;
      color: var(--text-primary);
      font-weight: 500;
    }
  }
}

.category-list {
  padding: 0 16px;
}

.category-card {
  cursor: pointer;

  &:active {
    background: #f9f9f9;
  }

  .cat-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 10px;

    .cat-name {
      font-size: 15px;
      font-weight: 600;
      color: var(--text-primary);
    }

    .cat-progress {
      font-size: 14px;
      color: var(--primary);
      font-weight: 600;
    }
  }

  .cat-items-preview {
    display: flex;
    align-items: center;
    gap: 6px;
    margin-top: 10px;

    .more-dots {
      color: var(--text-hint);
      font-size: 12px;
    }
  }
}

.hazard-stats {
  .hazard-header {
    display: flex;
    align-items: center;
    justify-content: space-between;

    span:first-child {
      font-size: 15px;
      font-weight: 500;
      color: var(--text-primary);
    }

    .hazard-count {
      font-size: 18px;
      font-weight: 700;
      color: var(--danger);
    }
  }
}
</style>
