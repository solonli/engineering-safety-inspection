<template>
  <div class="hazard-detail-page" v-if="hazard">
    <div class="page-header">
      <div class="back-btn" @click="$router.back()">&#8592;</div>
      <div class="page-title">隐患详情</div>
    </div>

    <div class="page-content-no-tab">
      <!-- Level Banner -->
      <div class="level-banner" :class="'banner-' + hazard.level">
        <span class="level-tag">{{ levelText }}</span>
        <span class="level-label">{{ hazard.level === 'major' ? '重大隐患' : hazard.level === 'serious' ? '严重隐患' : hazard.level === 'general' ? '一般隐患' : '轻微隐患' }}</span>
      </div>

      <!-- Hazard Info -->
      <div class="card">
        <div class="info-row">
          <span class="info-label">隐患描述</span>
        </div>
        <p class="info-desc">{{ hazard.description }}</p>

        <div class="info-row" style="margin-top: 12px;">
          <span class="info-label">来源检查项</span>
          <span class="info-value">{{ hazard.source_item || '-' }}</span>
        </div>
        <div class="info-row">
          <span class="info-label">所属分类</span>
          <span class="info-value">{{ hazard.category || '-' }}</span>
        </div>
        <div class="info-row">
          <span class="info-label">项目名称</span>
          <span class="info-value">{{ hazard.project_name }}</span>
        </div>
        <div class="info-row">
          <span class="info-label">发现日期</span>
          <span class="info-value">{{ hazard.found_date }}</span>
        </div>
        <div class="info-row">
          <span class="info-label">责任方</span>
          <span class="info-value">{{ hazard.responsible_party }}</span>
        </div>
        <div class="info-row">
          <span class="info-label">整改期限</span>
          <span class="info-value" :class="{ 'text-danger': isOverdue }">{{ hazard.deadline }}</span>
        </div>
        <div class="info-row">
          <span class="info-label">当前状态</span>
          <span class="tag" :class="statusClass(hazard.status)">{{ statusText(hazard.status) }}</span>
        </div>
      </div>

      <!-- Photos -->
      <div class="section-title">现场照片</div>
      <div class="card photo-card">
        <div class="photo-placeholder-area" v-if="!hazard.photos || hazard.photos.length === 0">
          <span>&#128247;</span>
          <p>暂无照片</p>
        </div>
        <div class="photo-grid" v-else>
          <div class="photo-thumb" v-for="(photo, i) in hazard.photos" :key="i">
            <img :src="photo" alt="现场照片" />
          </div>
        </div>
      </div>

      <!-- Rectification Suggestion -->
      <div class="section-title">整改建议</div>
      <div class="card suggestion-card">
        <p>{{ hazard.rectification_suggestion || '暂无整改建议' }}</p>
      </div>

      <!-- AI Solution -->
      <div class="section-title">AI整改方案</div>
      <div class="ai-card">
        <div class="ai-card-header">
          <span>&#129302; AI智能分析</span>
        </div>
        <p class="ai-card-content">{{ hazard.ai_solution || 'AI正在分析中...' }}</p>
      </div>

      <div style="height: 80px;"></div>
    </div>

    <!-- Bottom Actions -->
    <div class="bottom-action-bar">
      <button
        class="btn btn-outline"
        style="flex: 1;"
        @click="$router.push(`/hazard/${hazard.id}/review`)"
        v-if="hazard.status === 'pending_review'"
      >
        复查
      </button>
      <button
        class="btn btn-primary"
        style="flex: 1;"
        @click="handleAction"
      >
        {{ actionText }}
      </button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { getHazardDetail } from '@/api/hazard'
import type { Hazard } from '@/api/hazard'
import { ElMessage } from 'element-plus'

const route = useRoute()
const router = useRouter()
const hazard = ref<Hazard | null>(null)

const levelText = computed(() => {
  if (!hazard.value) return ''
  const map: Record<string, string> = {
    major: '重大', serious: '严重', general: '一般', minor: '轻微',
  }
  return map[hazard.value.level] || ''
})

const isOverdue = computed(() => {
  if (!hazard.value) return false
  return new Date(hazard.value.deadline) < new Date() && hazard.value.status !== 'closed'
})

const actionText = computed(() => {
  if (!hazard.value) return ''
  const map: Record<string, string> = {
    pending_rectify: '通知整改',
    rectifying: '催办',
    pending_review: '申请复查',
    closed: '查看报告',
  }
  return map[hazard.value.status] || '操作'
})

function statusClass(status: string) {
  const map: Record<string, string> = {
    pending_rectify: 'tag-danger', rectifying: 'tag-warning', pending_review: 'tag-info', closed: 'tag-success',
  }
  return map[status] || 'tag-default'
}

function statusText(status: string) {
  const map: Record<string, string> = {
    pending_rectify: '待整改', rectifying: '整改中', pending_review: '待复查', closed: '已闭合',
  }
  return map[status] || status
}

function handleAction() {
  if (!hazard.value) return
  if (hazard.value.status === 'pending_review') {
    router.push(`/hazard/${hazard.value.id}/review`)
  } else if (hazard.value.status === 'closed') {
    ElMessage.info('查看报告功能')
  } else {
    ElMessage.success('已通知责任方整改')
  }
}

onMounted(async () => {
  const id = Number(route.params.id)
  try {
    hazard.value = await getHazardDetail(id)
  } catch {
    ElMessage.error('加载失败')
    router.back()
  }
})
</script>

<style scoped lang="scss">
.hazard-detail-page {
  display: flex;
  flex-direction: column;
  height: 100%;
  background: var(--bg-page);
}

.level-banner {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 14px 16px;
  flex-shrink: 0;

  &.banner-major { background: linear-gradient(135deg, #F5222D, #FF4D4F); }
  &.banner-serious { background: linear-gradient(135deg, #FA8C16, #FFA940); }
  &.banner-general { background: linear-gradient(135deg, #1890FF, #40A9FF); }
  &.banner-minor { background: linear-gradient(135deg, #52C41A, #73D13D); }

  .level-tag {
    font-size: 24px;
  }

  .level-label {
    font-size: 16px;
    font-weight: 600;
    color: #fff;
  }
}

.card {
  .info-row {
    display: flex;
    align-items: center;
    justify-content: space-between;

    .info-label {
      font-size: 13px;
      color: var(--text-hint);
    }

    .info-value {
      font-size: 14px;
      color: var(--text-primary);
      font-weight: 500;

      &.text-danger {
        color: var(--danger);
      }
    }
  }

  .info-desc {
    font-size: 14px;
    color: var(--text-primary);
    line-height: 1.7;
    margin-top: 6px;
  }
}

.photo-card {
  .photo-placeholder-area {
    display: flex;
    flex-direction: column;
    align-items: center;
    padding: 30px;
    color: var(--text-hint);

    span { font-size: 36px; margin-bottom: 8px; }
    p { font-size: 13px; }
  }

  .photo-grid {
    display: flex;
    gap: 8px;
    flex-wrap: wrap;

    .photo-thumb {
      width: 80px;
      height: 80px;
      border-radius: 8px;
      overflow: hidden;
      background: #f5f5f5;

      img {
        width: 100%;
        height: 100%;
        object-fit: cover;
      }
    }
  }
}

.suggestion-card {
  p {
    font-size: 14px;
    color: var(--text-secondary);
    line-height: 1.7;
  }
}

.ai-card {
  margin: 0 16px;
  padding: 16px;
  background: linear-gradient(135deg, #E6F7FF, #BAE7FF);
  border-radius: 12px;
  border-left: 4px solid #1890FF;

  .ai-card-header {
    font-size: 14px;
    font-weight: 600;
    color: #096DD9;
    margin-bottom: 8px;
  }

  .ai-card-content {
    font-size: 13px;
    color: #0050B3;
    line-height: 1.7;
  }
}
</style>
