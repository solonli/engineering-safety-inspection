<template>
  <div class="check-item-page" v-if="item">
    <div class="page-header">
      <div class="back-btn" @click="$router.back()">&#8592;</div>
      <div class="page-title text-ellipsis">{{ item.name }}</div>
    </div>

    <div class="page-content-no-tab">
      <!-- Item Info -->
      <div class="card info-card">
        <div class="info-row">
          <span class="info-label">应得分</span>
          <span class="info-value score-highlight">{{ item.score }} 分</span>
        </div>
        <div class="info-row">
          <span class="info-label">所属分类</span>
          <span class="info-value">{{ categoryName }}</span>
        </div>
        <div class="info-row" v-if="item.regulation">
          <span class="info-label">规范条文</span>
          <span class="info-value regulation-text">{{ item.regulation }}</span>
        </div>
      </div>

      <!-- Status Selection -->
      <div class="section-title">检查结果</div>
      <div class="status-options">
        <div
          class="status-option"
          :class="{ active: selectedStatus === 'normal', 'opt-normal': true }"
          @click="selectStatus('normal')"
        >
          <div class="opt-icon">&#10003;</div>
          <div class="opt-info">
            <span class="opt-name">正常</span>
            <span class="opt-desc">检查合格，得满分 {{ item.score }} 分</span>
          </div>
        </div>

        <div
          class="status-option"
          :class="{ active: selectedStatus === 'problem', 'opt-problem': true }"
          @click="selectStatus('problem')"
        >
          <div class="opt-icon">&#10060;</div>
          <div class="opt-info">
            <span class="opt-name">有问题</span>
            <span class="opt-desc">发现问题，需要扣分</span>
          </div>
        </div>

        <div
          class="status-option"
          :class="{ active: selectedStatus === 'skipped', 'opt-skip': true }"
          @click="selectStatus('skipped')"
        >
          <div class="opt-icon">&#8682;</div>
          <div class="opt-info">
            <span class="opt-name">甩项</span>
            <span class="opt-desc">本次不检查此项</span>
          </div>
        </div>
      </div>

      <!-- Problem Templates (shown when "problem" selected) -->
      <template v-if="selectedStatus === 'problem'">
        <div class="section-title">选择问题类型</div>
        <div class="template-list" v-if="templates.length > 0">
          <TemplateCard
            v-for="tpl in templates"
            :key="tpl.id"
            :template="tpl"
            v-model="selectedTemplateId"
          />
        </div>
        <div class="empty-state" v-else style="padding: 30px;">
          <div class="empty-text">加载中...</div>
        </div>

        <!-- Auto-filled info -->
        <template v-if="selectedTemplate">
          <div class="section-title">隐患信息（已自动带入）</div>
          <div class="card auto-fill-card">
            <div class="fill-row">
              <span class="fill-label">&#10003; 问题描述</span>
              <span class="fill-tag">已带入</span>
            </div>
            <p class="fill-content">{{ selectedTemplate.description }}</p>

            <div class="fill-row" style="margin-top: 12px;">
              <span class="fill-label">&#10003; 隐患等级</span>
              <span class="fill-tag">已带入</span>
            </div>
            <p class="fill-content">
              <span class="tag" :class="levelClass">{{ levelText }}</span>
            </p>

            <div class="fill-row" style="margin-top: 12px;">
              <span class="fill-label">&#10003; 扣分</span>
              <span class="fill-tag">已带入</span>
            </div>
            <p class="fill-content deduction-highlight">-{{ selectedTemplate.deduction }} 分</p>

            <div class="fill-row" style="margin-top: 12px;">
              <span class="fill-label">&#10003; 整改建议</span>
              <span class="fill-tag">已带入</span>
            </div>
            <p class="fill-content">{{ selectedTemplate.rectification_suggestion }}</p>

            <div class="fill-row" style="margin-top: 12px;">
              <span class="fill-label">&#10003; 整改期限</span>
              <span class="fill-tag">已带入</span>
            </div>
            <p class="fill-content">{{ selectedTemplate.deadline_days }} 天</p>
          </div>

          <!-- Only need: responsible party + photos -->
          <div class="section-title">补充信息</div>
          <div class="card">
            <div class="form-label">责任方 <span class="required">*</span></div>
            <select v-model="responsibleParty" class="form-select">
              <option value="">请选择责任方</option>
              <option value="项目部">项目部</option>
              <option value="施工班组">施工班组</option>
              <option value="外架班组">外架班组</option>
              <option value="机电班组">机电班组</option>
              <option value="基坑班组">基坑班组</option>
              <option value="劳务分包">劳务分包</option>
            </select>

            <div class="form-label" style="margin-top: 16px;">现场照片</div>
            <PhotoUpload :max-count="6" />
          </div>
        </template>
      </template>

      <div style="height: 80px;"></div>
    </div>

    <!-- Bottom Action -->
    <div class="bottom-action-bar" v-if="selectedStatus">
      <button class="btn btn-primary" @click="confirmResult">
        <template v-if="selectedStatus === 'normal'">确认正常（{{ item.score }}分）</template>
        <template v-else-if="selectedStatus === 'problem' && selectedTemplate">
          确认上报（-{{ selectedTemplate.deduction }}分）
        </template>
        <template v-else-if="selectedStatus === 'problem'">
          请选择问题类型
        </template>
        <template v-else>确认甩项</template>
      </button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { getTaskDetail, updateCheckItemStatus } from '@/api/inspect'
import { getTemplatesByCategory } from '@/api/report'
import { submitHazard } from '@/api/report'
import type { CheckItem, InspectCategory } from '@/api/inspect'
import type { ProblemTemplate } from '@/api/report'
import TemplateCard from '@/components/TemplateCard.vue'
import PhotoUpload from '@/components/PhotoUpload.vue'
import { ElMessage } from 'element-plus'

const route = useRoute()
const router = useRouter()

const item = ref<CheckItem | null>(null)
const categoryName = ref('')
const selectedStatus = ref<string>('')
const templates = ref<ProblemTemplate[]>([])
const selectedTemplateId = ref<number | undefined>(undefined)
const responsibleParty = ref('')
const categoryId = ref(0)

const selectedTemplate = computed(() => {
  if (!selectedTemplateId.value) return null
  return templates.value.find(t => t.id === selectedTemplateId.value) || null
})

const levelClass = computed(() => {
  if (!selectedTemplate.value) return 'tag-default'
  const map: Record<string, string> = {
    major: 'tag-danger', serious: 'tag-warning', general: 'tag-info', minor: 'tag-default',
  }
  return map[selectedTemplate.value.level] || 'tag-default'
})

const levelText = computed(() => {
  if (!selectedTemplate.value) return ''
  const map: Record<string, string> = {
    major: '重大隐患', serious: '严重隐患', general: '一般隐患', minor: '轻微隐患',
  }
  return map[selectedTemplate.value.level] || ''
})

function selectStatus(status: string) {
  selectedStatus.value = status
  if (status !== 'problem') {
    selectedTemplateId.value = undefined
  }
}

watch(selectedStatus, (val) => {
  if (val === 'problem' && templates.value.length === 0) {
    loadTemplates()
  }
})

async function loadTemplates() {
  try {
    templates.value = await getTemplatesByCategory(categoryId.value)
  } catch {
    templates.value = []
  }
}

async function confirmResult() {
  if (!item.value) return
  const taskId = Number(route.params.taskId)

  if (selectedStatus.value === 'problem') {
    if (!selectedTemplate.value) {
      ElMessage.warning('请选择问题类型')
      return
    }
    if (!responsibleParty.value) {
      ElMessage.warning('请选择责任方')
      return
    }

    // Submit hazard report
    try {
      await submitHazard({
        task_id: taskId,
        item_id: item.value.id,
        template_id: selectedTemplate.value.id,
        description: selectedTemplate.value.description,
        level: selectedTemplate.value.level,
        deduction: selectedTemplate.value.deduction,
        rectification_suggestion: selectedTemplate.value.rectification_suggestion,
        deadline_days: selectedTemplate.value.deadline_days,
        responsible_party: responsibleParty.value,
      })
      await updateCheckItemStatus(taskId, item.value.id, 'problem', selectedTemplate.value.deduction)
      ElMessage.success('隐患已上报')
      router.back()
    } catch {
      ElMessage.error('上报失败')
    }
  } else {
    try {
      await updateCheckItemStatus(taskId, item.value.id, selectedStatus.value)
      ElMessage.success(selectedStatus.value === 'normal' ? '已标记为正常' : '已标记为甩项')
      router.back()
    } catch {
      ElMessage.error('操作失败')
    }
  }
}

onMounted(async () => {
  const taskId = Number(route.params.taskId)
  const itemId = Number(route.params.itemId)
  try {
    const task = await getTaskDetail(taskId)
    for (const cat of task.categories) {
      const found = cat.items.find(i => i.id === itemId)
      if (found) {
        item.value = found
        categoryName.value = cat.name
        categoryId.value = cat.id
        break
      }
    }
  } catch {
    ElMessage.error('加载失败')
    router.back()
  }
})
</script>

<style scoped lang="scss">
.check-item-page {
  display: flex;
  flex-direction: column;
  height: 100%;
  background: var(--bg-page);
}

.info-card {
  .info-row {
    display: flex;
    align-items: flex-start;
    justify-content: space-between;
    padding: 10px 0;
    border-bottom: 1px solid #F5F5F5;

    &:last-child { border-bottom: none; }

    .info-label {
      font-size: 14px;
      color: var(--text-hint);
      flex-shrink: 0;
    }

    .info-value {
      font-size: 14px;
      color: var(--text-primary);
      font-weight: 500;
      text-align: right;
      flex: 1;
      margin-left: 12px;

      &.score-highlight {
        color: var(--primary);
        font-size: 18px;
        font-weight: 700;
      }

      &.regulation-text {
        font-size: 12px;
        font-weight: 400;
        color: var(--text-secondary);
      }
    }
  }
}

.status-options {
  padding: 0 16px;
  display: flex;
  flex-direction: column;
  gap: 10px;

  .status-option {
    display: flex;
    align-items: center;
    gap: 14px;
    padding: 16px;
    background: #fff;
    border-radius: 12px;
    border: 2px solid transparent;
    cursor: pointer;
    transition: all 0.2s;
    box-shadow: 0 1px 4px rgba(0, 0, 0, 0.04);

    &:active { transform: scale(0.98); }

    &.active.opt-normal { border-color: #52C41A; background: #F6FFED; }
    &.active.opt-problem { border-color: #F5222D; background: #FFF1F0; }
    &.active.opt-skip { border-color: #FAAD14; background: #FFFBE6; }

    .opt-icon {
      font-size: 24px;
      flex-shrink: 0;
    }

    .opt-info {
      display: flex;
      flex-direction: column;
      gap: 2px;

      .opt-name {
        font-size: 16px;
        font-weight: 600;
        color: var(--text-primary);
      }

      .opt-desc {
        font-size: 13px;
        color: var(--text-hint);
      }
    }
  }
}

.template-list {
  padding: 0 16px;
}

.auto-fill-card {
  .fill-row {
    display: flex;
    align-items: center;
    gap: 8px;
    margin-bottom: 4px;

    .fill-label {
      font-size: 14px;
      font-weight: 500;
      color: var(--text-primary);
    }

    .fill-tag {
      font-size: 11px;
      color: #52C41A;
      background: #F6FFED;
      padding: 1px 6px;
      border-radius: 4px;
    }
  }

  .fill-content {
    font-size: 13px;
    color: var(--text-secondary);
    line-height: 1.6;
    padding-left: 4px;

    &.deduction-highlight {
      font-size: 20px;
      font-weight: 700;
      color: var(--danger);
    }
  }
}

.form-label {
  font-size: 14px;
  font-weight: 500;
  color: var(--text-primary);
  margin-bottom: 8px;

  .required {
    color: var(--danger);
  }
}

.form-select {
  width: 100%;
  height: 42px;
  border: 1.5px solid #E8E8E8;
  border-radius: 8px;
  padding: 0 12px;
  font-size: 14px;
  color: var(--text-primary);
  background: #fff;
  outline: none;

  &:focus {
    border-color: var(--primary);
  }
}
</style>
