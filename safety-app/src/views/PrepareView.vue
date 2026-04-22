<template>
  <div class="prepare-page">
    <div class="page-header">
      <div class="back-btn" @click="$router.back()">&#8592;</div>
      <div class="page-title">巡查准备</div>
    </div>

    <div class="page-content-no-tab">
      <div class="card">
        <h3 class="prepare-title">巡查前检查清单</h3>
        <div class="checklist">
          <div
            class="checklist-item"
            v-for="item in checklist"
            :key="item.id"
            @click="item.checked = !item.checked"
          >
            <div class="check-box" :class="{ checked: item.checked }">
              <span v-if="item.checked">&#10003;</span>
            </div>
            <span class="check-text">{{ item.text }}</span>
          </div>
        </div>
      </div>

      <div class="card" style="margin-top: 12px;">
        <h3 class="prepare-title">项目信息</h3>
        <div class="info-row">
          <span class="info-label">项目名称</span>
          <span class="info-value">万科城市花园A区</span>
        </div>
        <div class="info-row">
          <span class="info-label">巡查类型</span>
          <span class="info-value">建筑施工安全</span>
        </div>
        <div class="info-row">
          <span class="info-label">计划日期</span>
          <span class="info-value">2026-04-21</span>
        </div>
      </div>

      <div style="height: 80px;"></div>
    </div>

    <div class="bottom-action-bar">
      <button class="btn btn-primary" @click="startInspect">开始巡查</button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'

const route = useRoute()
const router = useRouter()

const checklist = ref([
  { id: 1, text: '已佩戴安全帽', checked: true },
  { id: 2, text: '已穿戴反光背心', checked: true },
  { id: 3, text: '已携带巡查表', checked: false },
  { id: 4, text: '已携带测量工具', checked: false },
  { id: 5, text: '已确认天气条件适宜', checked: true },
  { id: 6, text: '已了解上次巡查重点', checked: false },
])

function startInspect() {
  const allChecked = checklist.value.every(i => i.checked)
  if (!allChecked) {
    ElMessage.warning('请完成所有准备项')
    return
  }
  const taskId = route.params.taskId as string
  router.push(`/inspect/${taskId}`)
}
</script>

<style scoped lang="scss">
.prepare-page {
  display: flex;
  flex-direction: column;
  height: 100%;
  background: var(--bg-page);
}

.prepare-title {
  font-size: 16px;
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: 16px;
}

.checklist {
  .checklist-item {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 12px 0;
    border-bottom: 1px solid #F5F5F5;
    cursor: pointer;

    &:last-child { border-bottom: none; }

    .check-box {
      width: 24px;
      height: 24px;
      border: 2px solid #D9D9D9;
      border-radius: 6px;
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 14px;
      color: #fff;
      transition: all 0.2s;
      flex-shrink: 0;

      &.checked {
        background: var(--primary);
        border-color: var(--primary);
      }
    }

    .check-text {
      font-size: 15px;
      color: var(--text-primary);
    }
  }
}

.info-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 10px 0;
  border-bottom: 1px solid #F5F5F5;

  &:last-child { border-bottom: none; }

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
</style>
