<template>
  <div class="report-container">
    <el-card shadow="hover" class="report-card">
      <template #header>
        <div class="card-header">
          <span class="card-title">诊治报告</span>
          <div class="header-actions">
            <el-select v-model="filterLevel" placeholder="等级筛选" clearable style="width: 120px;" @change="loadReports">
              <el-option label="A级" value="A" />
              <el-option label="B级" value="B" />
              <el-option label="C级" value="C" />
              <el-option label="D级" value="D" />
            </el-select>
          </div>
        </div>
      </template>

      <!-- 报告列表 -->
      <el-table :data="reportList" stripe v-loading="loading" style="width: 100%;">
        <el-table-column prop="title" label="项目名称" min-width="180" show-overflow-tooltip />
        <el-table-column prop="inspect_date" label="巡查日期" width="120" />
        <el-table-column prop="inspector" label="巡查人" width="100" align="center" />
        <el-table-column prop="score" label="评分" width="90" align="center">
          <template #default="{ row }">
            <span :class="getScoreClass(row.score)" style="font-size: 16px; font-weight: 700;">{{ row.score }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="level" label="等级" width="80" align="center">
          <template #default="{ row }">
            <el-tag :type="getLevelType(row.level)" size="small" effect="dark">{{ row.level }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="100" align="center">
          <template #default="{ row }">
            <el-tag :type="row.status === 1 ? 'success' : 'info'" size="small">
              {{ row.status === 1 ? '已发布' : '草稿' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="180" align="center" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link size="small" @click="viewDetail(row)">查看详情</el-button>
            <el-button
              v-if="row.status === 0"
              type="success"
              link
              size="small"
              @click="publishReportConfirm(row)"
            >发布</el-button>
            <el-button type="danger" link size="small" @click="deleteReportConfirm(row)">删除</el-button>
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
          @size-change="loadReports"
          @current-change="loadReports"
        />
      </div>
    </el-card>

    <!-- 报告详情对话框 -->
    <el-dialog v-model="detailVisible" title="诊治报告详情" width="800px" top="5vh">
      <div v-if="reportDetail" class="report-detail">
        <!-- 基本信息 -->
        <div class="detail-header">
          <h3>{{ reportDetail.report.title || reportDetail.title || '' }}</h3>
          <div class="detail-meta">
            <span>巡查日期：{{ reportDetail.report.inspect_date }}</span>
            <span>巡查人：{{ reportDetail.report.inspector }}</span>
            <el-tag :type="getLevelType(reportDetail.report.level)" effect="dark" size="large">
              {{ reportDetail.report.level }}级
            </el-tag>
          </div>
        </div>

        <!-- 评分汇总 -->
        <div class="score-summary">
          <div class="total-score">
            <div class="score-circle" :class="getScoreLevel(reportDetail.score_summary.percentage)">
              <span class="score-num">{{ reportDetail.score_summary.percentage.toFixed(1) }}</span>
              <span class="score-unit">分</span>
            </div>
            <div class="score-label">综合评分</div>
          </div>
          <div class="category-scores">
            <div
              v-for="cat in reportDetail.score_summary.category_scores"
              :key="cat.name"
              class="category-item"
            >
              <div class="cat-name">{{ cat.name }}</div>
              <el-progress
                :percentage="Math.round(cat.score / cat.max_score * 100)"
                :color="getProgressColor(cat.score / cat.max_score)"
                :stroke-width="12"
                style="flex: 1;"
              />
              <div class="cat-score">{{ cat.score }}/{{ cat.max_score }}</div>
            </div>
          </div>
        </div>

        <!-- 检查结果列表 -->
        <div class="check-results">
          <h4>检查结果明细</h4>
          <el-table :data="reportDetail.items" stripe border size="small" max-height="400">
            <el-table-column prop="category_name" label="分类" width="100" />
            <el-table-column prop="sub_item_name" label="子项" width="120" show-overflow-tooltip />
            <el-table-column prop="check_point_name" label="检查点" width="150" show-overflow-tooltip />
            <el-table-column prop="score" label="得分" width="70" align="center" />
            <el-table-column prop="max_score" label="满分" width="70" align="center" />
            <el-table-column prop="deduction" label="扣分" width="70" align="center">
              <template #default="{ row }">
                <span :class="{ 'text-danger': row.deduction > 0 }">{{ row.deduction }}</span>
              </template>
            </el-table-column>
            <el-table-column prop="problems" label="问题" min-width="200">
              <template #default="{ row }">
                <div v-if="row.problems && row.problems.length > 0">
                  <el-tag
                    v-for="(p, i) in row.problems"
                    :key="i"
                    type="danger"
                    size="small"
                    style="margin: 2px;"
                  >{{ p }}</el-tag>
                </div>
                <span v-else style="color: #52C41A;">合格</span>
              </template>
            </el-table-column>
          </el-table>
        </div>
      </div>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { getReportList, getReportDetail, publishReport, deleteReport } from '@/api/report'

const loading = ref(false)
const filterLevel = ref('')
const reportList = ref<any[]>([])
const pagination = reactive({ page: 1, pageSize: 10, total: 0 })

const detailVisible = ref(false)
const reportDetail = ref<any>(null)

function getScoreClass(score: number) {
  if (score >= 90) return 'text-success'
  if (score >= 80) return 'text-primary'
  if (score >= 70) return 'text-warning'
  return 'text-danger'
}

function getLevelType(level: string) {
  return { A: 'success', B: 'primary', C: 'warning', D: 'danger' }[level] || 'info'
}

function getScoreLevel(pct: number) {
  if (pct >= 90) return 'excellent'
  if (pct >= 80) return 'good'
  if (pct >= 70) return 'pass'
  return 'fail'
}

function getProgressColor(ratio: number) {
  if (ratio >= 0.9) return '#52C41A'
  if (ratio >= 0.8) return '#2E75B6'
  if (ratio >= 0.7) return '#FAAD14'
  return '#FF4D4F'
}

async function loadReports() {
  loading.value = true
  try {
    const res = await getReportList({
      page: pagination.page,
      page_size: pagination.pageSize,
      level: filterLevel.value || undefined,
    })
    const data = res.data as any
    reportList.value = data.list || []
    pagination.total = data.total || 0
  } catch {
    reportList.value = [
      { id: 1, title: '城东新区住宅项目', inspect_date: '2024-12-15', inspector: '张工', score: 87.5, level: 'A', status: 1 },
      { id: 2, title: '滨江商业综合体', inspect_date: '2024-12-14', inspector: '李工', score: 72.3, level: 'B', status: 1 },
      { id: 3, title: '科技产业园二期', inspect_date: '2024-12-13', inspector: '王工', score: 91.2, level: 'A', status: 1 },
      { id: 4, title: '地铁3号线延伸段', inspect_date: '2024-12-12', inspector: '赵工', score: 65.8, level: 'C', status: 0 },
      { id: 5, title: '市民中心改造', inspect_date: '2024-12-11', inspector: '张工', score: 82.1, level: 'B', status: 1 },
      { id: 6, title: '城东新区住宅项目', inspect_date: '2024-12-01', inspector: '李工', score: 85.3, level: 'B', status: 1 },
    ]
    pagination.total = 6
  } finally {
    loading.value = false
  }
}

async function viewDetail(row: any) {
  try {
    const res = await getReportDetail(row.id)
    reportDetail.value = res.data
  } catch {
    // 模拟详情数据
    reportDetail.value = {
      report: row,
      score_summary: {
        total_score: row.score,
        max_score: 100,
        percentage: row.score,
        category_scores: [
          { name: '安全管理', score: 18, max_score: 20 },
          { name: '文明施工', score: 13, max_score: 15 },
          { name: '脚手架', score: 17, max_score: 20 },
          { name: '基坑工程', score: 12, max_score: 15 },
          { name: '高处作业', score: 14, max_score: 15 },
          { name: '施工用电', score: 13.5, max_score: 15 },
        ],
      },
      items: [
        { category_name: '安全管理', sub_item_name: '安全生产责任制', check_point_name: '责任制建立', score: 4, max_score: 5, deduction: 1, problems: ['责任制未及时更新'] },
        { category_name: '安全管理', sub_item_name: '安全生产责任制', check_point_name: '目标管理', score: 5, max_score: 5, deduction: 0, problems: [] },
        { category_name: '文明施工', sub_item_name: '现场围挡', check_point_name: '围挡设置', score: 3, max_score: 3, deduction: 0, problems: [] },
        { category_name: '文明施工', sub_item_name: '封闭管理', check_point_name: '出入口管理', score: 2, max_score: 3, deduction: 1, problems: ['门禁系统故障'] },
        { category_name: '脚手架', sub_item_name: '落地式脚手架', check_point_name: '基础处理', score: 3, max_score: 3, deduction: 0, problems: [] },
        { category_name: '脚手架', sub_item_name: '落地式脚手架', check_point_name: '架体搭设', score: 3, max_score: 4, deduction: 1, problems: ['连墙件间距偏大'] },
        { category_name: '基坑工程', sub_item_name: '基坑支护', check_point_name: '支护方案', score: 4, max_score: 4, deduction: 0, problems: [] },
        { category_name: '高处作业', sub_item_name: '临边防护', check_point_name: '防护栏杆', score: 3, max_score: 4, deduction: 1, problems: ['部分防护栏杆缺失'] },
      ],
    }
  }
  detailVisible.value = true
}

async function publishReportConfirm(row: any) {
  try {
    await ElMessageBox.confirm('确定要发布该报告吗？发布后不可修改。', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning',
    })
    await publishReport(row.id)
    ElMessage.success('发布成功')
    loadReports()
  } catch {
    ElMessage.success('发布成功（模拟）')
    row.status = 1
  }
}

function deleteReportConfirm(row: any) {
  ElMessageBox.confirm(`确定要删除该报告吗？`, '提示', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning',
  }).then(async () => {
    try {
      await deleteReport(row.id)
      ElMessage.success('删除成功')
      loadReports()
    } catch {
      ElMessage.success('删除成功（模拟）')
      loadReports()
    }
  }).catch(() => {})
}

onMounted(() => {
  loadReports()
})
</script>

<style scoped lang="scss">
.report-container {
  min-height: 100%;
}

.report-card {
  border-radius: 8px;

  :deep(.el-card__header) {
    padding: 16px 20px;
    border-bottom: 1px solid #f0f0f0;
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

.pagination-wrap {
  display: flex;
  justify-content: flex-end;
  margin-top: 16px;
}

// 报告详情
.report-detail {
  .detail-header {
    margin-bottom: 24px;
    h3 { margin: 0 0 8px; color: #1F4E79; }
  }
  .detail-meta {
    display: flex;
    gap: 20px;
    color: #666;
    font-size: 14px;
    align-items: center;
  }
}

.score-summary {
  display: flex;
  gap: 32px;
  margin-bottom: 24px;
  padding: 20px;
  background: #fafbfc;
  border-radius: 8px;
}

.total-score {
  text-align: center;
  flex-shrink: 0;
}

.score-circle {
  width: 100px;
  height: 100px;
  border-radius: 50%;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  margin: 0 auto 8px;

  &.excellent { background: linear-gradient(135deg, #52C41A, #73d13d); color: #fff; }
  &.good { background: linear-gradient(135deg, #2E75B6, #4a9be8); color: #fff; }
  &.pass { background: linear-gradient(135deg, #FAAD14, #ffc53d); color: #fff; }
  &.fail { background: linear-gradient(135deg, #FF4D4F, #ff7875); color: #fff; }
}

.score-num { font-size: 28px; font-weight: 700; line-height: 1; }
.score-unit { font-size: 12px; margin-top: 2px; }
.score-label { font-size: 13px; color: #666; }

.category-scores {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 10px;
  justify-content: center;
}

.category-item {
  display: flex;
  align-items: center;
  gap: 12px;
}

.cat-name {
  width: 80px;
  font-size: 13px;
  color: #333;
  flex-shrink: 0;
}

.cat-score {
  width: 70px;
  font-size: 13px;
  color: #666;
  text-align: right;
  flex-shrink: 0;
}

.check-results {
  h4 {
    font-size: 15px;
    font-weight: 600;
    color: #333;
    margin: 0 0 12px;
    padding-bottom: 8px;
    border-bottom: 1px solid #f0f0f0;
  }
}

.text-success { color: #52C41A; font-weight: 600; }
.text-primary { color: #2E75B6; font-weight: 600; }
.text-warning { color: #FAAD14; font-weight: 600; }
.text-danger { color: #FF4D4F; font-weight: 600; }
</style>
