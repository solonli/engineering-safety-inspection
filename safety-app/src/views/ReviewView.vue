<template>
  <div class="review-page" v-if="hazard">
    <div class="page-header">
      <div class="back-btn" @click="$router.back()">&#8592;</div>
      <div class="page-title">隐患复查</div>
    </div>

    <div class="page-content-no-tab">
      <!-- Hazard Summary -->
      <div class="card">
        <div class="review-header">
          <span class="tag" :class="levelClass(hazard.level)">{{ levelText }}</span>
          <span class="review-title">{{ hazard.description }}</span>
        </div>
        <div class="review-meta">
          <span>项目: {{ hazard.project_name }}</span>
          <span>责任方: {{ hazard.responsible_party }}</span>
          <span>期限: {{ hazard.deadline }}</span>
        </div>
      </div>

      <!-- Rectification Status -->
      <div class="section-title">整改情况</div>
      <div class="card">
        <div class="form-group">
          <div class="form-label">整改结果 <span class="required">*</span></div>
          <div class="result-options">
            <div
              class="result-option"
              :class="{ active: reviewResult === 'passed' }"
              @click="reviewResult = 'passed'"
            >
              &#10003; 整改合格
            </div>
            <div
              class="result-option"
              :class="{ active: reviewResult === 'failed' }"
              @click="reviewResult = 'failed'"
            >
              &#10060; 整改不合格
            </div>
          </div>
        </div>

        <div class="form-group" style="margin-top: 16px;">
          <div class="form-label">复查说明</div>
          <textarea
            v-model="reviewNote"
            class="form-textarea"
            placeholder="请输入复查说明..."
            rows="4"
          ></textarea>
        </div>

        <div class="form-group" style="margin-top: 16px;">
          <div class="form-label">复查照片</div>
          <PhotoUpload :max-count="6" />
        </div>
      </div>

      <!-- Original Suggestion -->
      <div class="section-title">原整改建议</div>
      <div class="card">
        <p class="suggestion-text">{{ hazard.rectification_suggestion }}</p>
      </div>

      <div style="height: 80px;"></div>
    </div>

    <!-- Bottom Action -->
    <div class="bottom-action-bar">
      <button class="btn btn-primary" @click="submitReview">提交复查</button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { getHazardDetail } from '@/api/hazard'
import type { Hazard } from '@/api/hazard'
import PhotoUpload from '@/components/PhotoUpload.vue'
import { ElMessage } from 'element-plus'

const route = useRoute()
const router = useRouter()
const hazard = ref<Hazard | null>(null)
const reviewResult = ref('')
const reviewNote = ref('')

const levelText = computed(() => {
  if (!hazard.value) return ''
  const map: Record<string, string> = {
    major: '重大', serious: '严重', general: '一般', minor: '轻微',
  }
  return map[hazard.value.level] || ''
})

function levelClass(level: string) {
  const map: Record<string, string> = {
    major: 'tag-danger', serious: 'tag-warning', general: 'tag-info', minor: 'tag-default',
  }
  return map[level] || 'tag-default'
}

function submitReview() {
  if (!reviewResult.value) {
    ElMessage.warning('请选择整改结果')
    return
  }
  ElMessage.success(reviewResult.value === 'passed' ? '复查通过，隐患已闭合' : '复查不通过，已退回整改')
  router.replace('/hazard')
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
.review-page {
  display: flex;
  flex-direction: column;
  height: 100%;
  background: var(--bg-page);
}

.review-header {
  display: flex;
  align-items: flex-start;
  gap: 8px;
  margin-bottom: 12px;

  .review-title {
    font-size: 15px;
    font-weight: 500;
    color: var(--text-primary);
    flex: 1;
    line-height: 1.5;
  }
}

.review-meta {
  display: flex;
  flex-direction: column;
  gap: 6px;
  font-size: 13px;
  color: var(--text-hint);
  padding-top: 12px;
  border-top: 1px solid #F0F0F0;
}

.form-group {
  .form-label {
    font-size: 14px;
    font-weight: 500;
    color: var(--text-primary);
    margin-bottom: 8px;

    .required { color: var(--danger); }
  }
}

.result-options {
  display: flex;
  gap: 10px;

  .result-option {
    flex: 1;
    padding: 14px;
    border: 2px solid #E8E8E8;
    border-radius: 12px;
    text-align: center;
    font-size: 15px;
    font-weight: 500;
    cursor: pointer;
    transition: all 0.2s;

    &:active { transform: scale(0.97); }

    &.active:first-child {
      border-color: #52C41A;
      background: #F6FFED;
      color: #389E0D;
    }

    &.active:last-child {
      border-color: #F5222D;
      background: #FFF1F0;
      color: #F5222D;
    }
  }
}

.form-textarea {
  width: 100%;
  border: 1.5px solid #E8E8E8;
  border-radius: 8px;
  padding: 10px 12px;
  font-size: 14px;
  color: var(--text-primary);
  outline: none;
  resize: none;
  font-family: inherit;

  &:focus { border-color: var(--primary); }

  &::placeholder { color: #C0C4CC; }
}

.suggestion-text {
  font-size: 14px;
  color: var(--text-secondary);
  line-height: 1.7;
}
</style>
