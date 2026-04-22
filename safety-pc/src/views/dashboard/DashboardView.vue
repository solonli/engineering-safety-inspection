<template>
  <div class="dashboard-container">
    <!-- 统计卡片 -->
    <el-row :gutter="20" class="stat-row">
      <el-col :span="6" v-for="item in statCards" :key="item.title">
        <div class="stat-card" :style="{ borderTop: `3px solid ${item.color}` }">
          <div class="stat-icon" :style="{ background: item.color + '15', color: item.color }">
            <el-icon :size="28"><component :is="item.icon" /></el-icon>
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ item.value }}</div>
            <div class="stat-title">{{ item.title }}</div>
          </div>
          <div class="stat-trend" :class="item.trend > 0 ? 'up' : 'down'">
            <el-icon><Top v-if="item.trend > 0" /><Bottom v-else /></el-icon>
            {{ Math.abs(item.trend) }}%
          </div>
        </div>
      </el-col>
    </el-row>

    <!-- 图表区域 -->
    <el-row :gutter="20" class="chart-row">
      <el-col :span="16">
        <el-card shadow="hover" class="chart-card">
          <template #header>
            <div class="card-header">
              <span class="card-title">评分趋势</span>
              <el-radio-group v-model="trendPeriod" size="small">
                <el-radio-button value="week">近7天</el-radio-button>
                <el-radio-button value="month">近30天</el-radio-button>
                <el-radio-button value="quarter">近3月</el-radio-button>
              </el-radio-group>
            </div>
          </template>
          <div ref="trendChartRef" class="chart-container"></div>
        </el-card>
      </el-col>
      <el-col :span="8">
        <el-card shadow="hover" class="chart-card">
          <template #header>
            <div class="card-header">
              <span class="card-title">隐患等级分布</span>
            </div>
          </template>
          <div ref="pieChartRef" class="chart-container"></div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 最近巡查记录 -->
    <el-card shadow="hover" class="record-card">
      <template #header>
        <div class="card-header">
          <span class="card-title">最近巡查记录</span>
          <el-button type="primary" link>查看全部</el-button>
        </div>
      </template>
      <el-table :data="recentRecords" stripe style="width: 100%">
        <el-table-column prop="project_name" label="项目名称" min-width="180" />
        <el-table-column prop="inspect_date" label="巡查日期" width="120" />
        <el-table-column prop="inspector" label="巡查人" width="100" />
        <el-table-column prop="score" label="评分" width="80" align="center">
          <template #default="{ row }">
            <span :class="getScoreClass(row.score)">{{ row.score }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="level" label="等级" width="80" align="center">
          <template #default="{ row }">
            <el-tag :type="getLevelType(row.level)" size="small">{{ row.level }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="hazard_count" label="隐患数" width="80" align="center">
          <template #default="{ row }">
            <span :class="{ 'text-danger': row.hazard_count > 0 }">{{ row.hazard_count }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="100" align="center">
          <template #default="{ row }">
            <el-tag :type="row.status === '已发布' ? 'success' : 'info'" size="small">{{ row.status }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="100" align="center">
          <template #default="{ row }">
            <el-button type="primary" link size="small" @click="viewReport(row)">查看</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted, watch, nextTick } from 'vue'
import { useRouter } from 'vue-router'
import * as echarts from 'echarts'
import { OfficeBuilding, Calendar, WarningFilled, CircleCheck, Top, Bottom } from '@element-plus/icons-vue'
import { getReportList } from '@/api/report'
import { getHazardStats } from '@/api/hazard'

const router = useRouter()
const trendChartRef = ref<HTMLElement>()
const pieChartRef = ref<HTMLElement>()
const trendPeriod = ref('month')

let trendChart: echarts.ECharts | null = null
let pieChart: echarts.ECharts | null = null

// 统计卡片数据
const statCards = ref([
  { title: '项目总数', value: 0, icon: 'OfficeBuilding', color: '#2E75B6', trend: 12 },
  { title: '本月巡查', value: 0, icon: 'Calendar', color: '#52C41A', trend: 8 },
  { title: '隐患总数', value: 0, icon: 'WarningFilled', color: '#FF4D4F', trend: -15 },
  { title: '闭合率', value: '0%', icon: 'CircleCheck', color: '#FAAD14', trend: 5 },
])

// 最近巡查记录
const recentRecords = ref([
  {
    id: 1, project_name: '城东新区住宅项目', inspect_date: '2024-12-15',
    inspector: '张工', score: 87.5, level: 'A', hazard_count: 3, status: '已发布',
  },
  {
    id: 2, project_name: '滨江商业综合体', inspect_date: '2024-12-14',
    inspector: '李工', score: 72.3, level: 'B', hazard_count: 8, status: '已发布',
  },
  {
    id: 3, project_name: '科技产业园二期', inspect_date: '2024-12-13',
    inspector: '王工', score: 91.2, level: 'A', hazard_count: 1, status: '已发布',
  },
  {
    id: 4, project_name: '地铁3号线延伸段', inspect_date: '2024-12-12',
    inspector: '赵工', score: 65.8, level: 'C', hazard_count: 12, status: '草稿',
  },
  {
    id: 5, project_name: '市民中心改造', inspect_date: '2024-12-11',
    inspector: '张工', score: 82.1, level: 'B', hazard_count: 5, status: '已发布',
  },
])

function getScoreClass(score: number) {
  if (score >= 90) return 'text-success'
  if (score >= 80) return 'text-primary'
  if (score >= 70) return 'text-warning'
  return 'text-danger'
}

function getLevelType(level: string) {
  const map: Record<string, string> = { A: 'success', B: 'primary', C: 'warning', D: 'danger' }
  return map[level] || 'info'
}

function viewReport(row: any) {
  router.push('/report')
}

// 初始化趋势图
function initTrendChart() {
  if (!trendChartRef.value) return
  trendChart = echarts.init(trendChartRef.value)

  const option: echarts.EChartsOption = {
    tooltip: { trigger: 'axis' },
    grid: { left: '3%', right: '4%', bottom: '3%', top: '10%', containLabel: true },
    xAxis: {
      type: 'category',
      boundaryGap: false,
      data: ['12/09', '12/10', '12/11', '12/12', '12/13', '12/14', '12/15'],
      axisLine: { lineStyle: { color: '#ddd' } },
      axisLabel: { color: '#666' },
    },
    yAxis: {
      type: 'value',
      min: 50,
      max: 100,
      axisLine: { show: false },
      axisTick: { show: false },
      splitLine: { lineStyle: { color: '#f0f0f0' } },
      axisLabel: { color: '#666' },
    },
    series: [
      {
        name: '巡查评分',
        type: 'line',
        smooth: true,
        data: [78, 82, 81, 66, 91, 72, 88],
        lineStyle: { color: '#2E75B6', width: 3 },
        itemStyle: { color: '#2E75B6' },
        areaStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: 'rgba(46, 117, 182, 0.3)' },
            { offset: 1, color: 'rgba(46, 117, 182, 0.02)' },
          ]),
        },
      },
    ],
  }
  trendChart.setOption(option)
}

// 初始化饼图
function initPieChart() {
  if (!pieChartRef.value) return
  pieChart = echarts.init(pieChartRef.value)

  const option: echarts.EChartsOption = {
    tooltip: { trigger: 'item', formatter: '{b}: {c} ({d}%)' },
    legend: { bottom: '5%', left: 'center' },
    series: [
      {
        name: '隐患等级',
        type: 'pie',
        radius: ['40%', '65%'],
        center: ['50%', '45%'],
        avoidLabelOverlap: false,
        itemStyle: { borderRadius: 6, borderColor: '#fff', borderWidth: 2 },
        label: { show: false },
        emphasis: { label: { show: true, fontSize: 14, fontWeight: 'bold' } },
        data: [
          { value: 5, name: '重大隐患', itemStyle: { color: '#FF4D4F' } },
          { value: 18, name: '一般隐患', itemStyle: { color: '#FAAD14' } },
          { value: 35, name: '轻微隐患', itemStyle: { color: '#2E75B6' } },
        ],
      },
    ],
  }
  pieChart.setOption(option)
}

// 加载API数据
async function loadDashboardData() {
  try {
    const [reportRes, hazardRes] = await Promise.allSettled([
      getReportList({ page: 1, page_size: 5 }),
      getHazardStats(),
    ])

    if (reportRes.status === 'fulfilled' && reportRes.value.data) {
      const data = reportRes.value.data as any
      if (data.list && data.list.length > 0) {
        recentRecords.value = data.list
      }
    }

    if (hazardRes.status === 'fulfilled' && hazardRes.value.data) {
      const stats = hazardRes.value.data as any
      statCards.value[2].value = stats.total || 0
      statCards.value[3].value = stats.close_rate ? stats.close_rate + '%' : '0%'
    }
  } catch (e) {
    // 使用模拟数据
    statCards.value[0].value = 12
    statCards.value[1].value = 28
    statCards.value[2].value = 58
    statCards.value[3].value = '85%'
  }
}

function handleResize() {
  trendChart?.resize()
  pieChart?.resize()
}

onMounted(async () => {
  await nextTick()
  initTrendChart()
  initPieChart()
  loadDashboardData()
  window.addEventListener('resize', handleResize)
})

onUnmounted(() => {
  window.removeEventListener('resize', handleResize)
  trendChart?.dispose()
  pieChart?.dispose()
})

watch(trendPeriod, () => {
  // 切换时间范围时更新图表数据
  if (trendChart) {
    const dataMap: Record<string, number[]> = {
      week: [78, 82, 81, 66, 91, 72, 88],
      month: [75, 78, 80, 76, 82, 85, 79, 81, 83, 86, 84, 88],
      quarter: [70, 72, 75, 73, 78, 80, 76, 82, 85, 79, 83, 86],
    }
    const labelMap: Record<string, string[]> = {
      week: ['12/09', '12/10', '12/11', '12/12', '12/13', '12/14', '12/15'],
      month: ['11/16', '11/19', '11/22', '11/25', '11/28', '12/01', '12/04', '12/07', '12/08', '12/09', '12/10', '12/11'],
      quarter: ['10月', '10月', '10月', '10月', '11月', '11月', '11月', '11月', '12月', '12月', '12月', '12月'],
    }
    trendChart.setOption({
      xAxis: { data: labelMap[trendPeriod.value] },
      series: [{ data: dataMap[trendPeriod.value] }],
    })
  }
})
</script>

<style scoped lang="scss">
.dashboard-container {
  min-height: 100%;
}

.stat-row {
  margin-bottom: 20px;
}

.stat-card {
  background: #fff;
  border-radius: 8px;
  padding: 20px;
  display: flex;
  align-items: center;
  gap: 16px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
  transition: all 0.3s;

  &:hover {
    transform: translateY(-2px);
    box-shadow: 0 6px 20px rgba(0, 0, 0, 0.1);
  }
}

.stat-icon {
  width: 56px;
  height: 56px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.stat-info {
  flex: 1;
}

.stat-value {
  font-size: 28px;
  font-weight: 700;
  color: #333;
  line-height: 1.2;
}

.stat-title {
  font-size: 13px;
  color: #999;
  margin-top: 4px;
}

.stat-trend {
  font-size: 12px;
  display: flex;
  align-items: center;
  gap: 2px;

  &.up { color: #52C41A; }
  &.down { color: #FF4D4F; }
}

.chart-row {
  margin-bottom: 20px;
}

.chart-card {
  border-radius: 8px;

  :deep(.el-card__header) {
    padding: 16px 20px;
    border-bottom: 1px solid #f0f0f0;
  }

  :deep(.el-card__body) {
    padding: 16px 20px;
  }
}

.card-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.card-title {
  font-size: 15px;
  font-weight: 600;
  color: #333;
}

.chart-container {
  height: 300px;
}

.record-card {
  border-radius: 8px;

  :deep(.el-card__header) {
    padding: 16px 20px;
    border-bottom: 1px solid #f0f0f0;
  }
}

.text-success { color: #52C41A; font-weight: 600; }
.text-primary { color: #2E75B6; font-weight: 600; }
.text-warning { color: #FAAD14; font-weight: 600; }
.text-danger { color: #FF4D4F; font-weight: 600; }
</style>
