<template>
  <div class="hazard-report-page">
    <div class="page-header">
      <div class="back-btn" @click="goBack">&#8592;</div>
      <div class="page-title">隐患上报</div>
    </div>

    <!-- Steps Indicator -->
    <div class="steps-bar">
      <div class="step-item" :class="{ active: step >= 1, done: step > 1 }">
        <div class="step-num">1</div>
        <span>选分类</span>
      </div>
      <div class="step-line" :class="{ active: step > 1 }"></div>
      <div class="step-item" :class="{ active: step >= 2, done: step > 2 }">
        <div class="step-num">2</div>
        <span>选检查项</span>
      </div>
      <div class="step-line" :class="{ active: step > 2 }"></div>
      <div class="step-item" :class="{ active: step >= 3, done: step > 3 }">
        <div class="step-num">3</div>
        <span>选问题</span>
      </div>
      <div class="step-line" :class="{ active: step > 3 }"></div>
      <div class="step-item" :class="{ active: step >= 4 }">
        <div class="step-num">4</div>
        <span>确认上报</span>
      </div>
    </div>

    <div class="page-content-no-tab">
      <!-- Step 1: Select Category -->
      <template v-if="step === 1">
        <div class="section-title">选择检查分类</div>
        <div class="category-grid">
          <div
            class="category-option card"
            :class="{ active: selectedCategoryId === cat.id }"
            v-for="cat in categories"
            :key="cat.id"
            @click="selectCategory(cat)"
          >
            <div class="cat-icon">{{ cat.icon }}</div>
            <span class="cat-name">{{ cat.name }}</span>
            <span class="cat-count">{{ cat.count }}项</span>
          </div>
        </div>
      </template>

      <!-- Step 2: Select Check Item -->
      <template v-if="step === 2">
        <div class="section-title">选择检查项</div>
        <div class="item-list">
          <div
            class="card item-option"
            :class="{ active: selectedItemId === item.id }"
            v-for="item in checkItems"
            :key="item.id"
            @click="selectedItemId = item.id"
          >
            <div class="item-name">{{ item.name }}</div>
            <div class="item-meta">应得分: {{ item.score }}分</div>
          </div>
        </div>
      </template>

      <!-- Step 3: Select Problem Template -->
      <template v-if="step === 3">
        <div class="section-title">选择问题类型</div>
        <div class="template-list">
          <TemplateCard
            v-for="tpl in templates"
            :key="tpl.id"
            :template="tpl"
            v-model="selectedTemplateId"
          />
        </div>
      </template>

      <!-- Step 4: Confirm -->
      <template v-if="step === 4 && selectedTemplate">
        <div class="section-title">确认隐患信息</div>
        <div class="card confirm-card">
          <div class="confirm-row">
            <span class="confirm-label">检查分类</span>
            <span class="confirm-value">{{ selectedCategoryName }}</span>
          </div>
          <div class="confirm-row">
            <span class="confirm-label">检查项</span>
            <span class="confirm-value">{{ selectedCheckItemName }}</span>
          </div>
          <div class="confirm-row">
            <span class="confirm-label">问题描述</span>
            <span class="fill-tag">已带入</span>
          </div>
          <p class="confirm-desc">{{ selectedTemplate.description }}</p>
          <div class="confirm-row">
            <span class="confirm-label">隐患等级</span>
            <span class="fill-tag">已带入</span>
          </div>
          <p class="confirm-desc">
            <span class="tag" :class="levelClass">{{ levelText }}</span>
          </p>
          <div class="confirm-row">
            <span class="confirm-label">扣分</span>
            <span class="fill-tag">已带入</span>
          </div>
          <p class="confirm-desc deduction-text">-{{ selectedTemplate.deduction }} 分</p>
          <div class="confirm-row">
            <span class="confirm-label">整改建议</span>
            <span class="fill-tag">已带入</span>
          </div>
          <p class="confirm-desc">{{ selectedTemplate.rectification_suggestion }}</p>
          <div class="confirm-row">
            <span class="confirm-label">整改期限</span>
            <span class="fill-tag">已带入</span>
          </div>
          <p class="confirm-desc">{{ selectedTemplate.deadline_days }} 天</p>
        </div>

        <!-- Manual inputs -->
        <div class="card">
          <div class="form-label">责任方 <span class="required">*</span></div>
          <select v-model="responsibleParty" class="form-select">
            <option value="">请选择责任方</option>
            <option value="项目部">项目部</option>
            <option value="施工班组">施工班组</option>
            <option value="外架班组">外架班组</option>
            <option value="机电班组">机电班组</option>
            <option value="基坑班组">基坑班组</option>
          </select>

          <div class="form-label" style="margin-top: 16px;">现场照片</div>
          <PhotoUpload :max-count="6" />
        </div>
      </template>

      <div style="height: 80px;"></div>
    </div>

    <!-- Bottom Actions -->
    <div class="bottom-action-bar">
      <button class="btn btn-outline" @click="goBack" v-if="step > 1" style="flex: 1;">上一步</button>
      <button class="btn btn-primary" @click="nextStep" style="flex: 2;">
        <template v-if="step < 4">下一步</template>
        <template v-else>确认上报</template>
      </button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { getTaskDetail } from '@/api/inspect'
import { getTemplatesByCategory, submitHazard } from '@/api/report'
import type { ProblemTemplate } from '@/api/report'
import TemplateCard from '@/components/TemplateCard.vue'
import PhotoUpload from '@/components/PhotoUpload.vue'
import { ElMessage } from 'element-plus'

const route = useRoute()
const router = useRouter()

const step = ref(1)
const selectedCategoryId = ref<number | null>(null)
const selectedItemId = ref<number | null>(null)
const selectedTemplateId = ref<number | undefined>(undefined)
const responsibleParty = ref('')
const templates = ref<ProblemTemplate[]>([])

const categories = ref([
  { id: 1, name: '安全管理', icon: '&#128737;', count: 8 },
  { id: 2, name: '文明施工', icon: '&#127961;', count: 6 },
  { id: 3, name: '脚手架', icon: '&#127959;', count: 7 },
  { id: 4, name: '基坑工程', icon: '&#9875;', count: 6 },
])

const checkItems = ref<{ id: number; name: string; score: number }[]>([])

const selectedCategoryName = computed(() => {
  return categories.value.find(c => c.id === selectedCategoryId.value)?.name || ''
})

const selectedCheckItemName = computed(() => {
  return checkItems.value.find(i => i.id === selectedItemId.value)?.name || ''
})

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

async function selectCategory(cat: typeof categories.value[0]) {
  selectedCategoryId.value = cat.id
  selectedItemId.value = null
  selectedTemplateId.value = undefined

  // Load check items for this category
  try {
    const taskId = route.query.taskId ? Number(route.query.taskId) : 1
    const task = await getTaskDetail(taskId)
    const foundCat = task.categories.find(c => c.id === cat.id)
    if (foundCat) {
      checkItems.value = foundCat.items.map(i => ({ id: i.id, name: i.name, score: i.score }))
    } else {
      // Fallback items
      checkItems.value = [
        { id: 101, name: cat.name + '检查项1', score: 10 },
        { id: 102, name: cat.name + '检查项2', score: 8 },
        { id: 103, name: cat.name + '检查项3', score: 8 },
      ]
    }
  } catch {
    checkItems.value = [
      { id: 101, name: cat.name + '检查项1', score: 10 },
      { id: 102, name: cat.name + '检查项2', score: 8 },
    ]
  }
}

watch(selectedCategoryId, async (val) => {
  if (val) {
    try {
      templates.value = await getTemplatesByCategory(val)
    } catch {
      templates.value = []
    }
  }
})

function goBack() {
  if (step.value > 1) {
    step.value--
  } else {
    router.back()
  }
}

function nextStep() {
  if (step.value === 1 && !selectedCategoryId.value) {
    ElMessage.warning('请选择检查分类')
    return
  }
  if (step.value === 2 && !selectedItemId.value) {
    ElMessage.warning('请选择检查项')
    return
  }
  if (step.value === 3 && !selectedTemplateId.value) {
    ElMessage.warning('请选择问题类型')
    return
  }
  if (step.value === 4) {
    submitReport()
    return
  }
  step.value++
}

async function submitReport() {
  if (!responsibleParty.value) {
    ElMessage.warning('请选择责任方')
    return
  }
  try {
    await submitHazard({
      category_id: selectedCategoryId.value,
      item_id: selectedItemId.value,
      template_id: selectedTemplateId.value,
      description: selectedTemplate.value?.description,
      level: selectedTemplate.value?.level,
      deduction: selectedTemplate.value?.deduction,
      rectification_suggestion: selectedTemplate.value?.rectification_suggestion,
      deadline_days: selectedTemplate.value?.deadline_days,
      responsible_party: responsibleParty.value,
    })
    ElMessage.success('隐患上报成功！')
    router.replace('/hazard')
  } catch {
    ElMessage.error('上报失败')
  }
}
</script>

<style scoped lang="scss">
.hazard-report-page {
  display: flex;
  flex-direction: column;
  height: 100%;
  background: var(--bg-page);
}

.steps-bar {
  display: flex;
  align-items: center;
  padding: 16px 20px;
  background: #fff;
  flex-shrink: 0;

  .step-item {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 4px;

    .step-num {
      width: 26px;
      height: 26px;
      border-radius: 50%;
      background: #E8E8E8;
      color: #999;
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 13px;
      font-weight: 600;
      transition: all 0.2s;
    }

    span {
      font-size: 11px;
      color: #999;
    }

    &.active {
      .step-num {
        background: var(--primary);
        color: #fff;
      }
      span { color: var(--primary); }
    }

    &.done {
      .step-num {
        background: #52C41A;
        color: #fff;
      }
      span { color: #52C41A; }
    }
  }

  .step-line {
    flex: 1;
    height: 2px;
    background: #E8E8E8;
    margin: 0 6px;
    margin-bottom: 18px;
    transition: background 0.2s;

    &.active {
      background: #52C41A;
    }
  }
}

.category-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 12px;
  padding: 0 16px;

  .category-option {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 6px;
    padding: 20px 12px;
    cursor: pointer;
    border: 2px solid transparent;
    transition: all 0.2s;

    &:active { transform: scale(0.96); }

    &.active {
      border-color: var(--primary);
      background: var(--primary-bg);
    }

    .cat-icon {
      font-size: 32px;
    }

    .cat-name {
      font-size: 15px;
      font-weight: 600;
      color: var(--text-primary);
    }

    .cat-count {
      font-size: 12px;
      color: var(--text-hint);
    }
  }
}

.item-list {
  padding: 0 16px;

  .item-option {
    cursor: pointer;
    border: 2px solid transparent;
    margin-bottom: 10px;

    &:active { transform: scale(0.98); }

    &.active {
      border-color: var(--primary);
      background: var(--primary-bg);
    }

    .item-name {
      font-size: 15px;
      font-weight: 500;
      color: var(--text-primary);
    }

    .item-meta {
      font-size: 12px;
      color: var(--text-hint);
      margin-top: 4px;
    }
  }
}

.template-list {
  padding: 0 16px;
}

.confirm-card {
  .confirm-row {
    display: flex;
    align-items: center;
    gap: 8px;
    margin-bottom: 4px;

    .confirm-label {
      font-size: 14px;
      font-weight: 500;
      color: var(--text-primary);
    }

    .confirm-value {
      font-size: 14px;
      color: var(--text-secondary);
    }

    .fill-tag {
      font-size: 11px;
      color: #52C41A;
      background: #F6FFED;
      padding: 1px 6px;
      border-radius: 4px;
    }
  }

  .confirm-desc {
    font-size: 13px;
    color: var(--text-secondary);
    line-height: 1.6;
    padding-left: 4px;
    margin-bottom: 8px;

    &.deduction-text {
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

  .required { color: var(--danger); }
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

  &:focus { border-color: var(--primary); }
}
</style>
