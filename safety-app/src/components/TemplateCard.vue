<template>
  <div class="template-card" :class="{ selected: modelValue === template.id }" @click="$emit('update:modelValue', template.id)">
    <div class="template-header">
      <span class="template-name">{{ template.name }}</span>
      <span class="tag" :class="levelClass">{{ levelText }}</span>
    </div>
    <div class="template-desc">{{ template.description }}</div>
    <div class="template-footer">
      <span class="deduction" v-if="template.deduction">扣{{ template.deduction }}分</span>
      <span class="deadline">整改期限: {{ template.deadline_days }}天</span>
    </div>
    <div class="template-suggestion">
      <span class="suggestion-label">整改建议:</span>
      {{ template.rectification_suggestion?.substring(0, 50) }}...
    </div>
    <div class="selected-check" v-if="modelValue === template.id">&#10003;</div>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import type { ProblemTemplate } from '@/api/report'

const props = defineProps<{
  template: ProblemTemplate
  modelValue?: number
}>()

defineEmits<{
  'update:modelValue': [id: number]
}>()

const levelClass = computed(() => {
  const map: Record<string, string> = {
    major: 'tag-danger',
    serious: 'tag-warning',
    general: 'tag-info',
    minor: 'tag-default',
  }
  return map[props.template.level] || 'tag-default'
})

const levelText = computed(() => {
  const map: Record<string, string> = {
    major: '重大',
    serious: '严重',
    general: '一般',
    minor: '轻微',
  }
  return map[props.template.level] || '一般'
})
</script>

<style scoped lang="scss">
.template-card {
  background: #fff;
  border-radius: 12px;
  padding: 14px;
  margin-bottom: 10px;
  border: 2px solid transparent;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.06);
  cursor: pointer;
  transition: all 0.2s;
  position: relative;

  &:active {
    transform: scale(0.98);
  }

  &.selected {
    border-color: var(--primary);
    background: var(--primary-bg);
  }

  .template-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 8px;

    .template-name {
      font-size: 15px;
      font-weight: 600;
      color: var(--text-primary);
      flex: 1;
      margin-right: 8px;
    }
  }

  .template-desc {
    font-size: 13px;
    color: var(--text-secondary);
    line-height: 1.5;
    margin-bottom: 8px;
  }

  .template-footer {
    display: flex;
    align-items: center;
    gap: 12px;
    margin-bottom: 8px;

    .deduction {
      font-size: 14px;
      font-weight: 600;
      color: var(--danger);
    }

    .deadline {
      font-size: 12px;
      color: var(--text-hint);
    }
  }

  .template-suggestion {
    font-size: 12px;
    color: var(--text-hint);
    line-height: 1.5;
    background: #F9F9F9;
    padding: 8px;
    border-radius: 6px;

    .suggestion-label {
      color: var(--primary);
      font-weight: 500;
    }
  }

  .selected-check {
    position: absolute;
    top: 10px;
    right: 10px;
    width: 22px;
    height: 22px;
    background: var(--primary);
    color: #fff;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 14px;
    font-weight: bold;
  }
}
</style>
