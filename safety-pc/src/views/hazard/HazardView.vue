<template>
  <div class="hazard-container">
    <el-card shadow="hover" class="hazard-card">
      <template #header>
        <div class="card-header">
          <span class="card-title">隐患整改</span>
        </div>
      </template>

      <!-- 状态Tab -->
      <el-tabs v-model="activeStatus" @tab-change="loadHazards">
        <el-tab-pane label="全部" name="all" />
        <el-tab-pane name="pending">
          <template #label>
            <span>待整改</span>
            <el-badge :value="statusCounts.pending || 0" :max="99" class="tab-badge" />
          </template>
        </el-tab-pane>
        <el-tab-pane name="rectifying">
          <template #label>
            <span>整改中</span>
            <el-badge :value="statusCounts.rectifying || 0" :max="99" class="tab-badge" type="primary" />
          </template>
        </el-tab-pane>
        <el-tab-pane name="reviewing">
          <template #label>
            <span>待复查</span>
            <el-badge :value="statusCounts.reviewing || 0" :max="99" class="tab-badge" type="warning" />
          </template>
        </el-tab-pane>
        <el-tab-pane name="closed">
          <template #label>
            <span>已闭合</span>
          </template>
        </el-tab-pane>
      </el-tabs>

      <!-- 隐患列表 -->
      <el-table :data="hazardList" stripe v-loading="loading" style="width: 100%;">
        <el-table-column prop="description" label="问题描述" min-width="220" show-overflow-tooltip />
        <el-table-column prop="hazard_level" label="隐患等级" width="100" align="center">
          <template #default="{ row }">
            <el-tag :type="getHazardLevelType(row.hazard_level)" size="small">
              {{ getHazardLevelText(row.hazard_level) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="project_name" label="所属项目" width="160" show-overflow-tooltip />
        <el-table-column prop="status" label="状态" width="100" align="center">
          <template #default="{ row }">
            <el-tag :type="getStatusType(row.status)" size="small" effect="light">
              {{ getStatusText(row.status) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="rectify_deadline" label="整改期限" width="120" align="center">
          <template #default="{ row }">
            <span :class="{ 'text-danger': isOverdue(row.rectify_deadline) && row.status !== 'closed' }">
              {{ row.rectify_deadline }}
            </span>
          </template>
        </el-table-column>
        <el-table-column prop="responsible_person" label="责任人" width="100" align="center" />
        <el-table-column label="操作" width="160" align="center" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link size="small" @click="viewDetail(row)">详情</el-button>
            <el-button
              v-if="row.status === 'pending'"
              type="warning"
              link
              size="small"
              @click="showRectifyDialog(row)"
            >整改</el-button>
            <el-button
              v-if="row.status === 'reviewing'"
              type="success"
              link
              size="small"
              @click="showReviewDialog(row)"
            >复查</el-button>
          </template>
        </el-table-column>
      </el-table>

      <div class="pagination-wrap">
        <el-pagination
          v-model:current-page="pagination.page"
          v-model:page-size="pagination.pageSize"
          :total="pagination.total"
          :page-sizes="[10, 20, 50]"
          layout="total, sizes, prev, pager, next, jumper"
          @size-change="loadHazards"
          @current-change="loadHazards"
        />
      </div>
    </el-card>

    <!-- 隐患详情对话框 -->
    <el-dialog v-model="detailVisible" title="隐患详情" width="600px">
      <div v-if="currentHazard" class="hazard-detail">
        <el-descriptions :column="2" border>
          <el-descriptions-item label="问题描述" :span="2">{{ currentHazard.description }}</el-descriptions-item>
          <el-descriptions-item label="隐患等级">
            <el-tag :type="getHazardLevelType(currentHazard.hazard_level)">
              {{ getHazardLevelText(currentHazard.hazard_level) }}
            </el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="当前状态">
            <el-tag :type="getStatusType(currentHazard.status)">
              {{ getStatusText(currentHazard.status) }}
            </el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="所属项目">{{ currentHazard.project_name }}</el-descriptions-item>
          <el-descriptions-item label="整改期限">{{ currentHazard.rectify_deadline }}</el-descriptions-item>
          <el-descriptions-item label="责任人">{{ currentHazard.responsible_person || '-' }}</el-descriptions-item>
          <el-descriptions-item label="发现时间">{{ currentHazard.created_at }}</el-descriptions-item>
          <el-descriptions-item label="整改建议" :span="2">{{ currentHazard.suggestion }}</el-descriptions-item>
          <el-descriptions-item v-if="currentHazard.rectify_note" label="整改说明" :span="2">
            {{ currentHazard.rectify_note }}
          </el-descriptions-item>
          <el-descriptions-item v-if="currentHazard.review_note" label="复查说明" :span="2">
            {{ currentHazard.review_note }}
          </el-descriptions-item>
        </el-descriptions>
      </div>
    </el-dialog>

    <!-- 整改对话框 -->
    <el-dialog v-model="rectifyVisible" title="提交整改" width="500px" :close-on-click-modal="false">
      <el-form :model="rectifyForm" label-width="80px">
        <el-form-item label="整改说明">
          <el-input v-model="rectifyForm.note" type="textarea" :rows="4" placeholder="请描述整改措施" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="rectifyVisible = false">取消</el-button>
        <el-button type="primary" @click="submitRectify">提交整改</el-button>
      </template>
    </el-dialog>

    <!-- 复查对话框 -->
    <el-dialog v-model="reviewVisible" title="提交复查" width="500px" :close-on-click-modal="false">
      <el-form :model="reviewForm" label-width="80px">
        <el-form-item label="复查结果">
          <el-radio-group v-model="reviewForm.passed">
            <el-radio :value="true">通过（闭合隐患）</el-radio>
            <el-radio :value="false">不通过（退回整改）</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="复查说明">
          <el-input v-model="reviewForm.note" type="textarea" :rows="4" placeholder="请描述复查情况" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="reviewVisible = false">取消</el-button>
        <el-button type="primary" @click="submitReview">提交复查</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { getHazardList, submitRectification, submitReview as submitReviewApi } from '@/api/hazard'

const loading = ref(false)
const activeStatus = ref('all')
const hazardList = ref<any[]>([])
const pagination = reactive({ page: 1, pageSize: 10, total: 0 })
const statusCounts = ref<Record<string, number>>({})

const detailVisible = ref(false)
const currentHazard = ref<any>(null)

const rectifyVisible = ref(false)
const rectifyForm = reactive({ note: '' })
const rectifyingHazard = ref<any>(null)

const reviewVisible = ref(false)
const reviewForm = reactive({ passed: true, note: '' })
const reviewingHazard = ref<any>(null)

function getHazardLevelType(level: string) {
  return { major: 'danger', minor: 'warning', general: 'info' }[level] || 'info'
}
function getHazardLevelText(level: string) {
  return { major: '重大', minor: '一般', general: '轻微' }[level] || '未知'
}
function getStatusType(status: string) {
  return { pending: 'danger', rectifying: 'warning', reviewing: 'primary', closed: 'success' }[status] || 'info'
}
function getStatusText(status: string) {
  return { pending: '待整改', rectifying: '整改中', reviewing: '待复查', closed: '已闭合' }[status] || '未知'
}
function isOverdue(deadline: string) {
  return new Date(deadline) < new Date()
}

async function loadHazards() {
  loading.value = true
  try {
    const res = await getHazardList({
      page: pagination.page,
      page_size: pagination.pageSize,
      status: activeStatus.value === 'all' ? undefined : activeStatus.value,
    })
    const data = res.data as any
    hazardList.value = data.list || []
    pagination.total = data.total || 0
    statusCounts.value = data.status_counts || {}
  } catch {
    const mockData = [
      { id: 1, description: '脚手架连墙件间距偏大，存在安全隐患', hazard_level: 'major', project_name: '城东新区住宅项目', status: 'pending', rectify_deadline: '2024-12-20', responsible_person: '张工', suggestion: '按规范要求调整连墙件间距', created_at: '2024-12-15', updated_at: '', rectify_note: '', review_note: '' },
      { id: 2, description: '临边防护栏杆缺失', hazard_level: 'major', project_name: '滨江商业综合体', status: 'rectifying', rectify_deadline: '2024-12-22', responsible_person: '李工', suggestion: '立即安装防护栏杆', created_at: '2024-12-14', updated_at: '', rectify_note: '已安排人员安装', review_note: '' },
      { id: 3, description: '配电箱未设置漏电保护器', hazard_level: 'minor', project_name: '科技产业园二期', status: 'reviewing', rectify_deadline: '2024-12-18', responsible_person: '王工', suggestion: '安装合格的漏电保护器', created_at: '2024-12-12', updated_at: '', rectify_note: '已安装施耐德漏电保护器', review_note: '' },
      { id: 4, description: '安全警示标志设置不规范', hazard_level: 'general', project_name: '地铁3号线延伸段', status: 'closed', rectify_deadline: '2024-12-10', responsible_person: '赵工', suggestion: '按标准更换警示标志', created_at: '2024-12-05', updated_at: '', rectify_note: '已全部更换', review_note: '整改合格' },
      { id: 5, description: '基坑排水设施不畅', hazard_level: 'minor', project_name: '城东新区住宅项目', status: 'pending', rectify_deadline: '2024-12-25', responsible_person: '张工', suggestion: '清理排水沟，增设排水泵', created_at: '2024-12-16', updated_at: '', rectify_note: '', review_note: '' },
      { id: 6, description: '施工通道照明不足', hazard_level: 'general', project_name: '滨江商业综合体', status: 'closed', rectify_deadline: '2024-12-08', responsible_person: '李工', suggestion: '增设临时照明设施', created_at: '2024-12-03', updated_at: '', rectify_note: '已增设LED灯', review_note: '整改合格' },
    ]
    let filtered = mockData
    if (activeStatus.value !== 'all') {
      filtered = mockData.filter(h => h.status === activeStatus.value)
    }
    hazardList.value = filtered
    pagination.total = filtered.length
    statusCounts.value = {
      pending: mockData.filter(h => h.status === 'pending').length,
      rectifying: mockData.filter(h => h.status === 'rectifying').length,
      reviewing: mockData.filter(h => h.status === 'reviewing').length,
      closed: mockData.filter(h => h.status === 'closed').length,
    }
  } finally {
    loading.value = false
  }
}

function viewDetail(row: any) {
  currentHazard.value = row
  detailVisible.value = true
}

function showRectifyDialog(row: any) {
  rectifyingHazard.value = row
  rectifyForm.note = ''
  rectifyVisible.value = true
}

async function submitRectify() {
  if (!rectifyForm.note) {
    ElMessage.warning('请填写整改说明')
    return
  }
  try {
    await submitRectification(rectifyingHazard.value.id, { note: rectifyForm.note })
    ElMessage.success('整改已提交')
    rectifyVisible.value = false
    loadHazards()
  } catch {
    ElMessage.success('整改已提交（模拟）')
    rectifyVisible.value = false
    loadHazards()
  }
}

function showReviewDialog(row: any) {
  reviewingHazard.value = row
  reviewForm.passed = true
  reviewForm.note = ''
  reviewVisible.value = true
}

async function submitReview() {
  if (!reviewForm.note) {
    ElMessage.warning('请填写复查说明')
    return
  }
  try {
    await submitReviewApi(reviewingHazard.value.id, {
      note: reviewForm.note,
      passed: reviewForm.passed,
    })
    ElMessage.success('复查已提交')
    reviewVisible.value = false
    loadHazards()
  } catch {
    ElMessage.success('复查已提交（模拟）')
    reviewVisible.value = false
    loadHazards()
  }
}

onMounted(() => {
  loadHazards()
})
</script>

<style scoped lang="scss">
.hazard-container {
  min-height: 100%;
}

.hazard-card {
  border-radius: 8px;

  :deep(.el-card__header) {
    padding: 16px 20px;
    border-bottom: 1px solid #f0f0f0;
  }

  :deep(.el-tabs__header) {
    margin: 0 0 16px;
  }
}

.card-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.card-title {
  font-size: 16px;
  font-weight: 600;
  color: #333;
}

.tab-badge {
  margin-left: 6px;

  :deep(.el-badge__content) {
    font-size: 10px;
  }
}

.pagination-wrap {
  display: flex;
  justify-content: flex-end;
  margin-top: 16px;
}

.text-danger { color: #FF4D4F; font-weight: 600; }

.hazard-detail {
  :deep(.el-descriptions__label) {
    width: 100px;
    font-weight: 500;
  }
}
</style>
