<template>
  <div class="completion-page">
    <div class="page-content-no-tab">
      <!-- Success Icon -->
      <div class="success-section">
        <div class="success-icon">&#10004;</div>
        <h2 class="success-title">巡查完成！</h2>
        <p class="success-desc">报告已成功提交</p>
      </div>

      <!-- Stats -->
      <div class="stats-row">
        <div class="stat-item">
          <div class="stat-num">{{ totalItems }}</div>
          <div class="stat-label">检查项</div>
        </div>
        <div class="stat-divider"></div>
        <div class="stat-item">
          <div class="stat-num text-danger">{{ problemItems }}</div>
          <div class="stat-label">发现问题</div>
        </div>
        <div class="stat-divider"></div>
        <div class="stat-item">
          <div class="stat-num">{{ duration }}</div>
          <div class="stat-label">用时</div>
        </div>
      </div>

      <!-- Score Overview -->
      <div class="card score-card">
        <div class="score-header">
          <span>评分概览</span>
          <span class="grade-tag" :class="gradeClass">{{ grade }}</span>
        </div>

        <div class="score-main">
          <ScoreRing :score="totalScore" :size="100" :stroke-width="10" />
        </div>

        <div class="module-scores">
          <div class="module-row" v-for="mod in modules" :key="mod.name">
            <span class="module-name">{{ mod.name }}</span>
            <div class="module-bar">
              <div class="progress-bar">
                <div
                  class="progress-fill"
                  :style="{
                    width: (mod.score / mod.max * 100) + '%',
                    background: mod.score / mod.max >= 0.9 ? '#52C41A' : mod.score / mod.max >= 0.75 ? '#1890FF' : '#FAAD14'
                  }"
                ></div>
              </div>
            </div>
            <span class="module-score" :style="{ color: scoreColor(mod.score, mod.max) }">{{ mod.score }}/{{ mod.max }}</span>
          </div>
        </div>
      </div>

      <!-- Actions -->
      <div class="action-buttons">
        <button class="btn btn-primary" @click="$router.push('/inspect')">查看报告</button>
        <button class="btn btn-outline" @click="$router.push('/')">返回首页</button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue'
import ScoreRing from '@/components/ScoreRing.vue'

const totalItems = ref(27)
const problemItems = ref(2)
const duration = ref('45分钟')
const totalScore = ref(82)

const grade = computed(() => {
  if (totalScore.value >= 90) return '优秀'
  if (totalScore.value >= 80) return '良好'
  if (totalScore.value >= 70) return '合格'
  return '不合格'
})

const gradeClass = computed(() => {
  if (totalScore.value >= 90) return 'grade-excellent'
  if (totalScore.value >= 80) return 'grade-good'
  if (totalScore.value >= 70) return 'grade-pass'
  return 'grade-fail'
})

const modules = ref([
  { name: '安全管理', score: 42, max: 61 },
  { name: '文明施工', score: 18, max: 36 },
  { name: '脚手架', score: 10, max: 47 },
  { name: '基坑工程', score: 10, max: 41 },
])

function scoreColor(score: number, max: number) {
  const ratio = score / max
  if (ratio >= 0.9) return '#52C41A'
  if (ratio >= 0.75) return '#1890FF'
  if (ratio >= 0.6) return '#FAAD14'
  return '#F5222D'
}
</script>

<style scoped lang="scss">
.completion-page {
  height: 100%;
  background: var(--bg-page);
}

.success-section {
  text-align: center;
  padding: 40px 20px 24px;

  .success-icon {
    width: 72px;
    height: 72px;
    border-radius: 50%;
    background: linear-gradient(135deg, #52C41A, #73D13D);
    color: #fff;
    font-size: 36px;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    margin-bottom: 16px;
    box-shadow: 0 4px 16px rgba(82, 196, 26, 0.3);
  }

  .success-title {
    font-size: 24px;
    font-weight: 700;
    color: var(--text-primary);
    margin-bottom: 6px;
  }

  .success-desc {
    font-size: 14px;
    color: var(--text-hint);
  }
}

.stats-row {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 24px;
  padding: 20px;
  margin: 0 16px;
  background: #fff;
  border-radius: 12px;
  box-shadow: var(--shadow);

  .stat-item {
    text-align: center;

    .stat-num {
      font-size: 28px;
      font-weight: 700;
      color: var(--primary);
      line-height: 1.2;

      &.text-danger { color: var(--danger); }
    }

    .stat-label {
      font-size: 12px;
      color: var(--text-hint);
      margin-top: 4px;
    }
  }

  .stat-divider {
    width: 1px;
    height: 36px;
    background: #E8E8E8;
  }
}

.score-card {
  .score-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 16px;

    span:first-child {
      font-size: 16px;
      font-weight: 600;
      color: var(--text-primary);
    }

    .grade-tag {
      font-size: 14px;
      font-weight: 600;
      padding: 4px 12px;
      border-radius: 6px;

      &.grade-excellent { background: #F6FFED; color: #389E0D; }
      &.grade-good { background: #E6F7FF; color: #096DD9; }
      &.grade-pass { background: #FFFBE6; color: #D48806; }
      &.grade-fail { background: #FFF1F0; color: #F5222D; }
    }
  }

  .score-main {
    display: flex;
    justify-content: center;
    margin-bottom: 20px;
  }

  .module-scores {
    .module-row {
      display: flex;
      align-items: center;
      gap: 10px;
      margin-bottom: 12px;

      &:last-child { margin-bottom: 0; }

      .module-name {
        font-size: 13px;
        color: var(--text-secondary);
        width: 60px;
        flex-shrink: 0;
      }

      .module-bar {
        flex: 1;
      }

      .module-score {
        font-size: 13px;
        font-weight: 600;
        width: 50px;
        text-align: right;
        flex-shrink: 0;
      }
    }
  }
}

.action-buttons {
  padding: 24px 16px;
  display: flex;
  flex-direction: column;
  gap: 12px;
}
</style>
