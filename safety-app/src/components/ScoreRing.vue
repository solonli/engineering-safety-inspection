<template>
  <div class="score-ring">
    <svg width="size" height="size" :viewBox="`0 0 ${size} ${size}`">
      <!-- Background circle -->
      <circle
        :cx="size / 2"
        :cy="size / 2"
        :r="radius"
        fill="none"
        :stroke="bgColor"
        :stroke-width="strokeWidth"
      />
      <!-- Progress circle -->
      <circle
        :cx="size / 2"
        :cy="size / 2"
        :r="radius"
        fill="none"
        :stroke="color"
        :stroke-width="strokeWidth"
        :stroke-dasharray="circumference"
        :stroke-dashoffset="dashOffset"
        stroke-linecap="round"
        :transform="`rotate(-90 ${size / 2} ${size / 2})`"
        style="transition: stroke-dashoffset 0.8s ease"
      />
    </svg>
    <div class="score-text">
      <span class="score-value" :style="{ color }">{{ score }}</span>
      <span class="score-label" v-if="label">{{ label }}</span>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'

const props = withDefaults(defineProps<{
  score: number
  maxScore?: number
  size?: number
  strokeWidth?: number
  label?: string
}>(), {
  maxScore: 100,
  size: 80,
  strokeWidth: 8,
  label: '',
})

const radius = computed(() => (props.size - props.strokeWidth) / 2)
const circumference = computed(() => 2 * Math.PI * radius.value)
const percent = computed(() => Math.min(props.score / props.maxScore, 1))
const dashOffset = computed(() => circumference.value * (1 - percent.value))

const color = computed(() => {
  if (props.score >= 90) return '#52C41A'
  if (props.score >= 75) return '#1890FF'
  if (props.score >= 60) return '#FAAD14'
  return '#F5222D'
})

const bgColor = computed(() => {
  if (props.score >= 90) return '#F6FFED'
  if (props.score >= 75) return '#E6F7FF'
  if (props.score >= 60) return '#FFFBE6'
  return '#FFF1F0'
})
</script>

<style scoped lang="scss">
.score-ring {
  position: relative;
  display: inline-flex;
  align-items: center;
  justify-content: center;

  .score-text {
    position: absolute;
    display: flex;
    flex-direction: column;
    align-items: center;

    .score-value {
      font-size: 22px;
      font-weight: 700;
      line-height: 1;
    }

    .score-label {
      font-size: 11px;
      color: var(--text-hint);
      margin-top: 2px;
    }
  }
}
</style>
