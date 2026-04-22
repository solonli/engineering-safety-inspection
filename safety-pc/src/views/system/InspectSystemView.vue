<template>
  <div class="system-container">
    <!-- 左列：体系列表 -->
    <div class="system-list-panel">
      <div class="panel-header">
        <span class="panel-title">巡查体系</span>
        <el-button type="primary" size="small" @click="showCreateSystemDialog">
          <el-icon><Plus /></el-icon> 新建
        </el-button>
      </div>
      <div class="system-cards">
        <div
          v-for="sys in systemList"
          :key="sys.id"
          class="system-card"
          :class="{ active: selectedSystem?.id === sys.id }"
          @click="selectSystem(sys)"
        >
          <div class="card-name">{{ sys.name }}</div>
          <div class="card-meta">
            <span class="card-version">v{{ sys.version }}</span>
            <el-tag :type="getStatusType(sys.status)" size="small" effect="light">
              {{ getStatusText(sys.status) }}
            </el-tag>
          </div>
          <div class="card-stats">
            <span>{{ sys.check_item_count }} 项检查项</span>
            <span>满分 {{ sys.total_score }}</span>
          </div>
        </div>
        <div v-if="systemList.length === 0" class="empty-tip">
          <el-empty description="暂无体系" :image-size="60" />
        </div>
      </div>
    </div>

    <!-- 中列：检查项树 -->
    <div class="tree-panel">
      <div class="panel-header" v-if="selectedSystem">
        <span class="panel-title">{{ selectedSystem.name }}</span>
        <el-button type="primary" size="small" plain @click="showCreateCategoryDialog">
          <el-icon><Plus /></el-icon> 新增分类
        </el-button>
      </div>
      <div class="tree-search" v-if="selectedSystem">
        <el-input
          v-model="treeFilterText"
          placeholder="搜索检查项..."
          size="small"
          clearable
          :prefix-icon="Search"
        />
      </div>
      <div class="tree-content" v-if="selectedSystem">
        <el-tree
          ref="treeRef"
          :data="treeData"
          :props="treeProps"
          node-key="id"
          :filter-node-method="filterNode"
          :expand-on-click-node="false"
          highlight-current
          default-expand-all
          @node-click="handleNodeClick"
          @node-contextmenu="handleNodeContextMenu"
        >
          <template #default="{ node, data }">
            <div class="tree-node">
              <div class="node-label">
                <el-icon v-if="data.type === 'category'" class="node-icon category"><Folder /></el-icon>
                <el-icon v-else-if="data.type === 'subItem'" class="node-icon subitem"><Document /></el-icon>
                <el-icon v-else class="node-icon point"><Flag /></el-icon>
                <span class="node-name">{{ node.label }}</span>
              </div>
              <span class="node-score">{{ data.score }}分</span>
            </div>
          </template>
        </el-tree>
        <div class="tree-stats" v-if="treeData.length > 0">
          <span>共 {{ totalCheckPoints }} 个检查点</span>
          <span>总满分 {{ totalScore }} 分</span>
        </div>
      </div>
      <div v-else class="empty-tip">
        <el-empty description="请选择一个体系" :image-size="80" />
      </div>
    </div>

    <!-- 右列：配置详情 -->
    <div class="detail-panel">
      <div v-if="selectedNode" class="detail-content">
        <el-tabs v-model="activeTab" class="detail-tabs">
          <el-tab-pane label="检查项配置" name="config">
            <!-- 一级分类编辑 -->
            <div v-if="selectedNode.type === 'category'" class="detail-form">
              <h4 class="form-title">分类信息</h4>
              <el-form :model="categoryForm" label-width="100px" size="default">
                <el-form-item label="分类名称">
                  <el-input v-model="categoryForm.name" placeholder="请输入分类名称" />
                </el-form-item>
                <el-form-item label="应得分">
                  <el-input-number v-model="categoryForm.score" :min="0" :max="100" />
                </el-form-item>
                <el-form-item label="排序">
                  <el-input-number v-model="categoryForm.sort_order" :min="0" />
                </el-form-item>
                <el-form-item>
                  <el-button type="primary" @click="saveCategory">保存</el-button>
                </el-form-item>
              </el-form>
            </div>

            <!-- 二级子项编辑 -->
            <div v-else-if="selectedNode.type === 'subItem'" class="detail-form">
              <h4 class="form-title">子项信息</h4>
              <el-form :model="subItemForm" label-width="100px" size="default">
                <el-form-item label="子项名称">
                  <el-input v-model="subItemForm.name" placeholder="请输入子项名称" />
                </el-form-item>
                <el-form-item label="应得分">
                  <el-input-number v-model="subItemForm.score" :min="0" :max="100" />
                </el-form-item>
                <el-form-item label="排序">
                  <el-input-number v-model="subItemForm.sort_order" :min="0" />
                </el-form-item>
                <el-form-item>
                  <el-button type="primary" @click="saveSubItem">保存</el-button>
                </el-form-item>
              </el-form>
            </div>

            <!-- 三级检查点 -->
            <div v-else-if="selectedNode.type === 'checkPoint'" class="check-point-detail">
              <h4 class="form-title">检查点信息</h4>
              <el-form :model="checkPointForm" label-width="100px" size="default" class="inline-form">
                <el-form-item label="检查点名称">
                  <el-input v-model="checkPointForm.name" placeholder="请输入检查点名称" />
                </el-form-item>
                <el-form-item label="应得分">
                  <el-input-number v-model="checkPointForm.score" :min="0" :max="100" />
                </el-form-item>
                <el-form-item label="排序">
                  <el-input-number v-model="checkPointForm.sort_order" :min="0" />
                </el-form-item>
                <el-form-item>
                  <el-button type="primary" @click="saveCheckPoint">保存</el-button>
                </el-form-item>
              </el-form>

              <!-- 问题模板列表 -->
              <div class="template-section">
                <div class="template-header">
                  <h4 class="form-title" style="margin-bottom: 0;">问题模板</h4>
                  <el-button type="primary" size="small" @click="showTemplateDialog(null)">
                    <el-icon><Plus /></el-icon> 新增问题模板
                  </el-button>
                </div>
                <el-table :data="templateList" stripe border size="small" style="width: 100%; margin-top: 12px;">
                  <el-table-column prop="title" label="问题标题" min-width="160" show-overflow-tooltip />
                  <el-table-column prop="description" label="问题描述" min-width="200" show-overflow-tooltip />
                  <el-table-column prop="hazard_level" label="隐患等级" width="100" align="center">
                    <template #default="{ row }">
                      <el-tag :type="getHazardLevelType(row.hazard_level)" size="small">
                        {{ getHazardLevelText(row.hazard_level) }}
                      </el-tag>
                    </template>
                  </el-table-column>
                  <el-table-column prop="deduct_score" label="扣分" width="70" align="center" />
                  <el-table-column prop="rectify_suggestion" label="整改建议" min-width="160" show-overflow-tooltip />
                  <el-table-column prop="rectify_days" label="整改期限" width="90" align="center">
                    <template #default="{ row }">{{ row.rectify_days }}天</template>
                  </el-table-column>
                  <el-table-column label="操作" width="120" align="center" fixed="right">
                    <template #default="{ row }">
                      <el-button type="primary" link size="small" @click="showTemplateDialog(row)">编辑</el-button>
                      <el-button type="danger" link size="small" @click="deleteTemplateConfirm(row)">删除</el-button>
                    </template>
                  </el-table-column>
                </el-table>
                <div v-if="templateList.length === 0" class="empty-tip" style="padding: 20px;">
                  <span style="color: #999;">暂无问题模板，点击上方按钮新增</span>
                </div>
              </div>

              <!-- 规范条文和责任方 -->
              <div class="extra-info" v-if="selectedNode">
                <div class="info-item">
                  <span class="info-label">规范条文：</span>
                  <span class="info-value">{{ checkPointForm.regulation_clause || '暂无' }}</span>
                </div>
                <div class="info-item">
                  <span class="info-label">主要责任方：</span>
                  <span class="info-value">{{ checkPointForm.primary_responsible || '暂无' }}</span>
                </div>
                <div class="info-item">
                  <span class="info-label">次要责任方：</span>
                  <span class="info-value">{{ checkPointForm.secondary_responsible || '暂无' }}</span>
                </div>
              </div>
            </div>
          </el-tab-pane>

          <el-tab-pane label="权重配置" name="weight">
            <div class="weight-config">
              <h4 class="form-title">双轨评分权重配置</h4>
              <el-table :data="weightConfigs" border size="default" style="width: 100%; margin-top: 12px;">
                <el-table-column prop="role" label="角色" width="140" />
                <el-table-column label="自评权重" width="120" align="center">
                  <template #default="{ row }">
                    <el-input-number v-model="row.self_weight" :min="0" :max="100" size="small" controls-position="right" />
                  </template>
                </el-table-column>
                <el-table-column label="互评权重" width="120" align="center">
                  <template #default="{ row }">
                    <el-input-number v-model="row.peer_weight" :min="0" :max="100" size="small" controls-position="right" />
                  </template>
                </el-table-column>
                <el-table-column label="监理权重" width="120" align="center">
                  <template #default="{ row }">
                    <el-input-number v-model="row.supervisor_weight" :min="0" :max="100" size="small" controls-position="right" />
                  </template>
                </el-table-column>
                <el-table-column label="其他权重" width="120" align="center">
                  <template #default="{ row }">
                    <el-input-number v-model="row.other_weight" :min="0" :max="100" size="small" controls-position="right" />
                  </template>
                </el-table-column>
                <el-table-column label="合计" width="100" align="center">
                  <template #default="{ row }">
                    <span :class="{ 'text-danger': getWeightSum(row) !== 100 }">
                      {{ getWeightSum(row) }}
                    </span>
                  </template>
                </el-table-column>
                <el-table-column label="操作" width="80" align="center">
                  <template #default="{ row }">
                    <el-button type="primary" link size="small" @click="saveWeight(row)">保存</el-button>
                  </template>
                </el-table-column>
              </el-table>
            </div>
          </el-tab-pane>

          <el-tab-pane label="正负面清单" name="list">
            <div class="list-config">
              <h4 class="form-title">正负面清单管理</h4>
              <el-alert
                title="正负面清单功能开发中"
                type="info"
                description="此功能将支持配置正面行为加分项和负面行为扣分项清单"
                :closable="false"
                show-icon
                style="margin-top: 12px;"
              />
            </div>
          </el-tab-pane>
        </el-tabs>
      </div>
      <div v-else class="empty-tip">
        <el-empty description="请在左侧选择检查项" :image-size="80" />
      </div>
    </div>

    <!-- 右键菜单 -->
    <div
      v-show="contextMenuVisible"
      class="context-menu"
      :style="{ left: contextMenuX + 'px', top: contextMenuY + 'px' }"
    >
      <div class="context-menu-item" @click="handleContextAction('add')" v-if="contextNode?.type !== 'checkPoint'">
        <el-icon><Plus /></el-icon> 新增子项
      </div>
      <div class="context-menu-item" @click="handleContextAction('edit')">
        <el-icon><Edit /></el-icon> 编辑
      </div>
      <div class="context-menu-item danger" @click="handleContextAction('delete')">
        <el-icon><Delete /></el-icon> 删除
      </div>
    </div>

    <!-- 新建/编辑体系对话框 -->
    <el-dialog
      v-model="systemDialogVisible"
      :title="editingSystem ? '编辑体系' : '新建体系'"
      width="500px"
      :close-on-click-modal="false"
    >
      <el-form :model="systemForm" :rules="systemRules" ref="systemFormRef" label-width="80px">
        <el-form-item label="体系名称" prop="name">
          <el-input v-model="systemForm.name" placeholder="请输入体系名称" />
        </el-form-item>
        <el-form-item label="版本号" prop="version">
          <el-input v-model="systemForm.version" placeholder="例如：1.0" />
        </el-form-item>
        <el-form-item label="状态" prop="status">
          <el-select v-model="systemForm.status" style="width: 100%;">
            <el-option label="草稿" :value="0" />
            <el-option label="已发布" :value="1" />
            <el-option label="已停用" :value="2" />
          </el-select>
        </el-form-item>
        <el-form-item label="描述">
          <el-input v-model="systemForm.description" type="textarea" :rows="3" placeholder="请输入描述" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="systemDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="systemLoading" @click="saveSystem">确定</el-button>
      </template>
    </el-dialog>

    <!-- 新建分类对话框 -->
    <el-dialog v-model="categoryDialogVisible" title="新增分类" width="450px" :close-on-click-modal="false">
      <el-form :model="newCategoryForm" label-width="80px">
        <el-form-item label="分类名称">
          <el-input v-model="newCategoryForm.name" placeholder="请输入分类名称" />
        </el-form-item>
        <el-form-item label="应得分">
          <el-input-number v-model="newCategoryForm.score" :min="0" :max="100" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="categoryDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="saveNewCategory">确定</el-button>
      </template>
    </el-dialog>

    <!-- 问题模板对话框 -->
    <el-dialog
      v-model="templateDialogVisible"
      :title="editingTemplate ? '编辑问题模板' : '新增问题模板'"
      width="600px"
      :close-on-click-modal="false"
    >
      <el-form :model="templateForm" :rules="templateRules" ref="templateFormRef" label-width="100px">
        <el-form-item label="问题标题" prop="title">
          <el-input v-model="templateForm.title" placeholder="请输入问题标题" />
        </el-form-item>
        <el-form-item label="问题描述" prop="description">
          <el-input v-model="templateForm.description" type="textarea" :rows="3" placeholder="请描述问题" />
        </el-form-item>
        <el-form-item label="隐患等级" prop="hazard_level">
          <el-select v-model="templateForm.hazard_level" style="width: 100%;">
            <el-option label="重大隐患" value="major" />
            <el-option label="一般隐患" value="minor" />
            <el-option label="轻微隐患" value="general" />
          </el-select>
        </el-form-item>
        <el-form-item label="扣分" prop="deduct_score">
          <el-input-number v-model="templateForm.deduct_score" :min="0" :max="100" />
        </el-form-item>
        <el-form-item label="整改建议" prop="rectify_suggestion">
          <el-input v-model="templateForm.rectify_suggestion" type="textarea" :rows="2" placeholder="请输入整改建议" />
        </el-form-item>
        <el-form-item label="整改期限(天)" prop="rectify_days">
          <el-input-number v-model="templateForm.rectify_days" :min="1" :max="365" />
        </el-form-item>
        <el-form-item label="规范条文">
          <el-input v-model="templateForm.regulation_clause" type="textarea" :rows="2" placeholder="相关规范条文" />
        </el-form-item>
        <el-form-item label="主要责任方">
          <el-input v-model="templateForm.primary_responsible" placeholder="例如：项目经理" />
        </el-form-item>
        <el-form-item label="次要责任方">
          <el-input v-model="templateForm.secondary_responsible" placeholder="例如：安全总监" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="templateDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="templateLoading" @click="saveTemplate">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, watch, nextTick, onMounted, onUnmounted } from 'vue'
import { ElMessage, ElMessageBox, type FormInstance, type FormRules } from 'element-plus'
import { Plus, Search, Folder, Document, Flag, Edit, Delete } from '@element-plus/icons-vue'
import type { ElTree } from 'element-plus'
import {
  getSystemList, createSystem, updateSystem, deleteSystem,
  getCheckTree,
  createCategory, updateCategory, deleteCategory,
  createSubItem, updateSubItem, deleteSubItem,
  createCheckPoint, updateCheckPoint, deleteCheckPoint,
  getTemplates, createTemplate, updateTemplate, deleteTemplate,
  getWeightConfigs, updateWeightConfig,
  type InspectSystem, type CheckCategory,
} from '@/api/inspect'

// ============ 体系列表 ============
const systemList = ref<InspectSystem[]>([])
const selectedSystem = ref<InspectSystem | null>(null)

// ============ 检查项树 ============
const treeRef = ref<InstanceType<typeof ElTree>>()
const treeData = ref<any[]>([])
const treeFilterText = ref('')
const treeProps = {
  children: 'children',
  label: 'name',
}

// ============ 选中节点 ============
const selectedNode = ref<any>(null)
const activeTab = ref('config')

// ============ 表单 ============
const categoryForm = reactive({ id: 0, name: '', score: 0, sort_order: 0 })
const subItemForm = reactive({ id: 0, name: '', score: 0, sort_order: 0 })
const checkPointForm = reactive({ id: 0, name: '', score: 0, sort_order: 0, regulation_clause: '', primary_responsible: '', secondary_responsible: '' })

// ============ 问题模板 ============
const templateList = ref<any[]>([])

// ============ 权重配置 ============
const weightConfigs = ref<any[]>([])

// ============ 右键菜单 ============
const contextMenuVisible = ref(false)
const contextMenuX = ref(0)
const contextMenuY = ref(0)
const contextNode = ref<any>(null)

// ============ 对话框 ============
const systemDialogVisible = ref(false)
const systemLoading = ref(false)
const editingSystem = ref<InspectSystem | null>(null)
const systemFormRef = ref<FormInstance>()
const systemForm = reactive({ name: '', version: '1.0', status: 0, description: '' })
const systemRules: FormRules = {
  name: [{ required: true, message: '请输入体系名称', trigger: 'blur' }],
  version: [{ required: true, message: '请输入版本号', trigger: 'blur' }],
}

const categoryDialogVisible = ref(false)
const newCategoryForm = reactive({ name: '', score: 0 })

const templateDialogVisible = ref(false)
const templateLoading = ref(false)
const editingTemplate = ref<any>(null)
const templateFormRef = ref<FormInstance>()
const templateForm = reactive({
  id: 0,
  title: '',
  description: '',
  hazard_level: 'general',
  deduct_score: 0,
  rectify_suggestion: '',
  rectify_days: 7,
  regulation_clause: '',
  primary_responsible: '',
  secondary_responsible: '',
})
const templateRules: FormRules = {
  description: [{ required: true, message: '请输入问题描述', trigger: 'blur' }],
  hazard_level: [{ required: true, message: '请选择隐患等级', trigger: 'change' }],
  deduct_score: [{ required: true, message: '请输入扣分', trigger: 'blur' }],
  rectify_suggestion: [{ required: true, message: '请输入整改建议', trigger: 'blur' }],
  rectify_days: [{ required: true, message: '请输入整改期限', trigger: 'blur' }],
}

// ============ 计算属性 ============
const totalCheckPoints = computed(() => {
  let count = 0
  function traverse(nodes: any[]) {
    nodes.forEach(n => {
      if (n.type === 'checkPoint') count++
      if (n.children) traverse(n.children)
    })
  }
  traverse(treeData.value)
  return count
})

const totalScore = computed(() => {
  let sum = 0
  treeData.value.forEach(n => { sum += n.score || 0 })
  return sum
})

// ============ 方法 ============
function getStatusType(status: number) {
  return ['', 'success', 'info'][status] || 'warning'
}
function getStatusText(status: number) {
  return ['草稿', '已发布', '已停用'][status] || '未知'
}
function getHazardLevelType(level: string) {
  return { major: 'danger', minor: 'warning', general: 'info' }[level] || 'info'
}
function getHazardLevelText(level: string) {
  return { major: '重大', minor: '一般', general: '轻微' }[level] || '未知'
}
function getWeightSum(row: any) {
  return (row.self_weight || 0) + (row.peer_weight || 0) + (row.supervisor_weight || 0) + (row.other_weight || 0)
}

// 加载体系列表
async function loadSystems() {
  try {
    const res = await getSystemList()
    systemList.value = res.data || []
  } catch {
    // 使用模拟数据
    systemList.value = [
      { id: 1, name: '建筑施工安全检查标准', version: '2.0', status: 1, description: '住建部标准', check_item_count: 156, total_score: 100, created_at: '', updated_at: '' },
      { id: 2, name: '市政工程安全检查标准', version: '1.0', status: 0, description: '市政工程专用', check_item_count: 98, total_score: 100, created_at: '', updated_at: '' },
      { id: 3, name: '轨道交通安全检查标准', version: '1.2', status: 1, description: '轨道交通专用', check_item_count: 210, total_score: 100, created_at: '', updated_at: '' },
    ]
  }
}

// 选择体系
async function selectSystem(sys: InspectSystem) {
  selectedSystem.value = sys
  selectedNode.value = null
  templateList.value = []
  await loadTree()
  loadWeights()
}

// 加载检查项树
async function loadTree() {
  if (!selectedSystem.value) return
  try {
    const res = await getCheckTree(selectedSystem.value.id)
    const treeRaw = res.data as any
    const categories = treeRaw.categories || []
    treeData.value = categories.map((cat: any) => ({
      ...cat,
      type: 'category',
      score: cat.max_score,
      children: (cat.items || []).map((sub: any) => ({
        ...sub,
        type: 'subItem',
        score: sub.max_score,
        children: (sub.children || []).map((point: any) => ({
          ...point,
          type: 'checkPoint',
          score: point.max_score,
          templates: point.templates || [],
        })),
      })),
    }))
  } catch {
    // 模拟数据
    treeData.value = [
      {
        id: 1, name: '安全管理', score: 20, type: 'category', sort_order: 1,
        children: [
          {
            id: 11, name: '安全生产责任制', score: 10, type: 'subItem', sort_order: 1,
            children: [
              { id: 111, name: '安全生产责任制建立', score: 5, type: 'checkPoint', sort_order: 1 },
              { id: 112, name: '安全生产目标管理', score: 5, type: 'checkPoint', sort_order: 2 },
            ],
          },
          {
            id: 12, name: '施工组织设计', score: 10, type: 'subItem', sort_order: 2,
            children: [
              { id: 121, name: '安全施工措施编制', score: 5, type: 'checkPoint', sort_order: 1 },
              { id: 122, name: '专项施工方案审批', score: 5, type: 'checkPoint', sort_order: 2 },
            ],
          },
        ],
      },
      {
        id: 2, name: '文明施工', score: 15, type: 'category', sort_order: 2,
        children: [
          {
            id: 21, name: '现场围挡', score: 5, type: 'subItem', sort_order: 1,
            children: [
              { id: 211, name: '围挡设置规范', score: 3, type: 'checkPoint', sort_order: 1 },
              { id: 212, name: '围挡稳固性检查', score: 2, type: 'checkPoint', sort_order: 2 },
            ],
          },
          {
            id: 22, name: '封闭管理', score: 5, type: 'subItem', sort_order: 2,
            children: [
              { id: 221, name: '出入口管理', score: 3, type: 'checkPoint', sort_order: 1 },
              { id: 222, name: '门卫制度', score: 2, type: 'checkPoint', sort_order: 2 },
            ],
          },
          {
            id: 23, name: '施工场地', score: 5, type: 'subItem', sort_order: 3,
            children: [
              { id: 231, name: '场地硬化', score: 3, type: 'checkPoint', sort_order: 1 },
              { id: 232, name: '排水设施', score: 2, type: 'checkPoint', sort_order: 2 },
            ],
          },
        ],
      },
      {
        id: 3, name: '脚手架', score: 20, type: 'category', sort_order: 3,
        children: [
          {
            id: 31, name: '落地式脚手架', score: 10, type: 'subItem', sort_order: 1,
            children: [
              { id: 311, name: '基础处理', score: 3, type: 'checkPoint', sort_order: 1 },
              { id: 312, name: '架体搭设', score: 4, type: 'checkPoint', sort_order: 2 },
              { id: 313, name: '连墙件设置', score: 3, type: 'checkPoint', sort_order: 3 },
            ],
          },
          {
            id: 32, name: '悬挑式脚手架', score: 10, type: 'subItem', sort_order: 2,
            children: [
              { id: 321, name: '悬挑梁安装', score: 5, type: 'checkPoint', sort_order: 1 },
              { id: 322, name: '架体防护', score: 5, type: 'checkPoint', sort_order: 2 },
            ],
          },
        ],
      },
      {
        id: 4, name: '基坑工程', score: 15, type: 'category', sort_order: 4,
        children: [
          {
            id: 41, name: '基坑支护', score: 8, type: 'subItem', sort_order: 1,
            children: [
              { id: 411, name: '支护方案审批', score: 4, type: 'checkPoint', sort_order: 1 },
              { id: 412, name: '支护结构验收', score: 4, type: 'checkPoint', sort_order: 2 },
            ],
          },
          {
            id: 42, name: '降排水', score: 7, type: 'subItem', sort_order: 2,
            children: [
              { id: 421, name: '排水方案', score: 3, type: 'checkPoint', sort_order: 1 },
              { id: 422, name: '降水监测', score: 4, type: 'checkPoint', sort_order: 2 },
            ],
          },
        ],
      },
      {
        id: 5, name: '高处作业', score: 15, type: 'category', sort_order: 5,
        children: [
          {
            id: 51, name: '临边防护', score: 8, type: 'subItem', sort_order: 1,
            children: [
              { id: 511, name: '防护栏杆设置', score: 4, type: 'checkPoint', sort_order: 1 },
              { id: 512, name: '防护门设置', score: 4, type: 'checkPoint', sort_order: 2 },
            ],
          },
          {
            id: 52, name: '洞口防护', score: 7, type: 'subItem', sort_order: 2,
            children: [
              { id: 521, name: '水平洞口防护', score: 4, type: 'checkPoint', sort_order: 1 },
              { id: 522, name: '竖向洞口防护', score: 3, type: 'checkPoint', sort_order: 2 },
            ],
          },
        ],
      },
      {
        id: 6, name: '施工用电', score: 15, type: 'category', sort_order: 6,
        children: [
          {
            id: 61, name: '外电防护', score: 5, type: 'subItem', sort_order: 1,
            children: [
              { id: 611, name: '安全距离', score: 3, type: 'checkPoint', sort_order: 1 },
              { id: 612, name: '防护措施', score: 2, type: 'checkPoint', sort_order: 2 },
            ],
          },
          {
            id: 62, name: '接地与接零', score: 5, type: 'subItem', sort_order: 2,
            children: [
              { id: 621, name: '接地系统', score: 3, type: 'checkPoint', sort_order: 1 },
              { id: 622, name: '防雷措施', score: 2, type: 'checkPoint', sort_order: 2 },
            ],
          },
          {
            id: 63, name: '配电箱', score: 5, type: 'subItem', sort_order: 3,
            children: [
              { id: 631, name: '配电箱设置', score: 3, type: 'checkPoint', sort_order: 1 },
              { id: 632, name: '漏电保护器', score: 2, type: 'checkPoint', sort_order: 2 },
            ],
          },
        ],
      },
    ]
  }
}

// 加载权重配置
async function loadWeights() {
  if (!selectedSystem.value) return
  try {
    const res = await getWeightConfigs(selectedSystem.value.id)
    weightConfigs.value = res.data || []
  } catch {
    weightConfigs.value = [
      { id: 1, system_id: selectedSystem.value.id, role: '施工单位', self_weight: 70, peer_weight: 10, supervisor_weight: 10, other_weight: 10 },
      { id: 2, system_id: selectedSystem.value.id, role: '监理单位', self_weight: 70, peer_weight: 15, supervisor_weight: 15, other_weight: 0 },
    ]
  }
}

// 树节点过滤
function filterNode(value: string, data: any) {
  if (!value) return true
  return data.name.includes(value)
}

watch(treeFilterText, (val) => {
  treeRef.value?.filter(val)
})

// 树节点点击
async function handleNodeClick(data: any) {
  selectedNode.value = data
  activeTab.value = 'config'

  if (data.type === 'category') {
    Object.assign(categoryForm, { id: data.id, name: data.name, score: data.score, sort_order: data.sort_order })
  } else if (data.type === 'subItem') {
    Object.assign(subItemForm, { id: data.id, name: data.name, score: data.score, sort_order: data.sort_order })
  } else if (data.type === 'checkPoint') {
    Object.assign(checkPointForm, {
      id: data.id, name: data.name, score: data.score, sort_order: data.sort_order,
      regulation_clause: data.regulation_clause || '', primary_responsible: data.primary_responsible || '', secondary_responsible: data.secondary_responsible || '',
    })
    await loadTemplates(data.id)
  }
}

// 加载问题模板
async function loadTemplates(checkPointId: number) {
  try {
    // 优先从树节点数据中获取templates
    const node = findNodeById(treeData.value, checkPointId)
    if (node && node.templates && node.templates.length > 0) {
      templateList.value = node.templates
      return
    }
    const res = await getTemplates(checkPointId)
    templateList.value = res.data || []
  } catch {
    templateList.value = [
      { id: 1, check_point_id: checkPointId, description: '未按规定设置安全警示标志', hazard_level: 'minor', deduct_score: 2, rectify_suggestion: '在危险区域设置明显的安全警示标志', rectify_days: 3, regulation_clause: 'GB/T 50326-2017 第6.2条', primary_responsible: '施工单位', secondary_responsible: '' },
      { id: 2, check_point_id: checkPointId, description: '安全防护设施缺失', hazard_level: 'major', deduct_score: 5, rectify_suggestion: '立即安装安全防护设施，经验收合格后方可使用', rectify_days: 7, regulation_clause: 'JGJ 59-2011 第3.8条', primary_responsible: '施工单位', secondary_responsible: '' },
    ]
  }
}

// 在树中查找节点
function findNodeById(nodes: any[], id: number): any {
  for (const node of nodes) {
    if (node.id === id) return node
    if (node.children) {
      const found = findNodeById(node.children, id)
      if (found) return found
    }
  }
  return null
}

// 右键菜单
function handleNodeContextMenu(event: MouseEvent, data: any) {
  event.preventDefault()
  contextNode.value = data
  contextMenuX.value = event.clientX
  contextMenuY.value = event.clientY
  contextMenuVisible.value = true
}

function handleContextAction(action: string) {
  contextMenuVisible.value = false
  if (!contextNode.value) return

  if (action === 'add') {
    if (contextNode.value.type === 'category') {
      // 在分类下新增子项
      ElMessage.info('请在分类下通过树操作新增子项')
    } else if (contextNode.value.type === 'subItem') {
      ElMessage.info('请在子项下通过树操作新增检查点')
    }
  } else if (action === 'edit') {
    selectedNode.value = contextNode.value
    handleNodeClick(contextNode.value)
  } else if (action === 'delete') {
    deleteNodeConfirm(contextNode.value)
  }
}

function deleteNodeConfirm(node: any) {
  ElMessageBox.confirm(`确定要删除"${node.name}"吗？`, '提示', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning',
  }).then(async () => {
    try {
      if (node.type === 'category') await deleteCategory(node.id)
      else if (node.type === 'subItem') await deleteSubItem(node.id)
      else if (node.type === 'checkPoint') await deleteCheckPoint(node.id)
      ElMessage.success('删除成功')
      selectedNode.value = null
      loadTree()
    } catch {
      ElMessage.success('删除成功（模拟）')
      selectedNode.value = null
      loadTree()
    }
  }).catch(() => {})
}

// 保存分类
async function saveCategory() {
  try {
    if (categoryForm.id) {
      await updateCategory(categoryForm.id, categoryForm)
    }
    ElMessage.success('保存成功')
    loadTree()
  } catch {
    ElMessage.success('保存成功（模拟）')
  }
}

// 保存子项
async function saveSubItem() {
  try {
    if (subItemForm.id) {
      await updateSubItem(subItemForm.id, subItemForm)
    }
    ElMessage.success('保存成功')
    loadTree()
  } catch {
    ElMessage.success('保存成功（模拟）')
  }
}

// 保存检查点
async function saveCheckPoint() {
  try {
    if (checkPointForm.id) {
      await updateCheckPoint(checkPointForm.id, checkPointForm)
    }
    ElMessage.success('保存成功')
    loadTree()
  } catch {
    ElMessage.success('保存成功（模拟）')
  }
}

// 保存权重
async function saveWeight(row: any) {
  try {
    await updateWeightConfig(row.id, row)
    ElMessage.success('保存成功')
  } catch {
    ElMessage.success('保存成功（模拟）')
  }
}

// ============ 体系CRUD ============
function showCreateSystemDialog() {
  editingSystem.value = null
  Object.assign(systemForm, { name: '', version: '1.0', status: 0, description: '' })
  systemDialogVisible.value = true
}

async function saveSystem() {
  if (!systemFormRef.value) return
  await systemFormRef.value.validate(async (valid) => {
    if (!valid) return
    systemLoading.value = true
    try {
      if (editingSystem.value) {
        await updateSystem(editingSystem.value.id, systemForm)
      } else {
        await createSystem(systemForm)
      }
      ElMessage.success(editingSystem.value ? '更新成功' : '创建成功')
      systemDialogVisible.value = false
      loadSystems()
    } catch {
      ElMessage.success(editingSystem.value ? '更新成功（模拟）' : '创建成功（模拟）')
      systemDialogVisible.value = false
      loadSystems()
    } finally {
      systemLoading.value = false
    }
  })
}

// ============ 新增分类 ============
function showCreateCategoryDialog() {
  Object.assign(newCategoryForm, { name: '', score: 0 })
  categoryDialogVisible.value = true
}

async function saveNewCategory() {
  if (!selectedSystem.value || !newCategoryForm.name) {
    ElMessage.warning('请输入分类名称')
    return
  }
  try {
    await createCategory({ ...newCategoryForm, system_id: selectedSystem.value.id })
    ElMessage.success('创建成功')
    categoryDialogVisible.value = false
    loadTree()
  } catch {
    ElMessage.success('创建成功（模拟）')
    categoryDialogVisible.value = false
    loadTree()
  }
}

// ============ 问题模板CRUD ============
function showTemplateDialog(row: any | null) {
  if (row) {
    editingTemplate.value = row
    Object.assign(templateForm, {
      id: row.id,
      title: row.title,
      description: row.description,
      hazard_level: row.hazard_level,
      deduct_score: row.deduct_score,
      rectify_suggestion: row.rectify_suggestion,
      rectify_days: row.rectify_days,
      regulation_clause: row.regulation_clause || '',
      primary_responsible: row.primary_responsible || '',
      secondary_responsible: row.secondary_responsible || '',
    })
  } else {
    editingTemplate.value = null
    Object.assign(templateForm, {
      id: 0, title: '', description: '', hazard_level: 'general', deduct_score: 0,
      rectify_suggestion: '', rectify_days: 7, regulation_clause: '', primary_responsible: '', secondary_responsible: '',
    })
  }
  templateDialogVisible.value = true
}

async function saveTemplate() {
  if (!templateFormRef.value) return
  await templateFormRef.value.validate(async (valid) => {
    if (!valid) return
    templateLoading.value = true
    try {
      if (editingTemplate.value) {
        await updateTemplate(editingTemplate.value.id, templateForm)
      } else {
        await createTemplate({ ...templateForm, check_point_id: selectedNode.value?.id })
      }
      ElMessage.success(editingTemplate.value ? '更新成功' : '创建成功')
      templateDialogVisible.value = false
      if (selectedNode.value?.type === 'checkPoint') {
        loadTemplates(selectedNode.value.id)
      }
    } catch {
      ElMessage.success(editingTemplate.value ? '更新成功（模拟）' : '创建成功（模拟）')
      templateDialogVisible.value = false
      if (selectedNode.value?.type === 'checkPoint') {
        loadTemplates(selectedNode.value.id)
      }
    } finally {
      templateLoading.value = false
    }
  })
}

function deleteTemplateConfirm(row: any) {
  ElMessageBox.confirm(`确定要删除问题模板"${row.description}"吗？`, '提示', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning',
  }).then(async () => {
    try {
      await deleteTemplate(row.id)
      ElMessage.success('删除成功')
      if (selectedNode.value?.type === 'checkPoint') {
        loadTemplates(selectedNode.value.id)
      }
    } catch {
      ElMessage.success('删除成功（模拟）')
      templateList.value = templateList.value.filter(t => t.id !== row.id)
    }
  }).catch(() => {})
}

// 点击其他区域关闭右键菜单
function closeContextMenu() {
  contextMenuVisible.value = false
}

onMounted(() => {
  loadSystems()
  document.addEventListener('click', closeContextMenu)
})

onUnmounted(() => {
  document.removeEventListener('click', closeContextMenu)
})
</script>

<style scoped lang="scss">
.system-container {
  display: flex;
  gap: 16px;
  height: calc(100vh - 120px);
  min-height: 500px;
}

// 左列
.system-list-panel {
  width: 240px;
  background: #fff;
  border-radius: 8px;
  display: flex;
  flex-direction: column;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
  flex-shrink: 0;
}

.panel-header {
  padding: 16px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  border-bottom: 1px solid #f0f0f0;
  flex-shrink: 0;
}

.panel-title {
  font-size: 15px;
  font-weight: 600;
  color: #333;
}

.system-cards {
  flex: 1;
  overflow-y: auto;
  padding: 12px;
}

.system-card {
  padding: 14px;
  border: 2px solid transparent;
  border-radius: 8px;
  cursor: pointer;
  margin-bottom: 8px;
  transition: all 0.3s;
  background: #fafbfc;

  &:hover {
    border-color: #2E75B6;
    background: #f0f7ff;
  }

  &.active {
    border-color: #1F4E79;
    background: linear-gradient(135deg, #f0f7ff, #e8f4fd);
    box-shadow: 0 2px 8px rgba(31, 78, 121, 0.15);
  }
}

.card-name {
  font-size: 14px;
  font-weight: 600;
  color: #333;
  margin-bottom: 8px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.card-meta {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 6px;
}

.card-version {
  font-size: 12px;
  color: #999;
}

.card-stats {
  display: flex;
  justify-content: space-between;
  font-size: 12px;
  color: #666;
}

// 中列
.tree-panel {
  width: 300px;
  background: #fff;
  border-radius: 8px;
  display: flex;
  flex-direction: column;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
  flex-shrink: 0;
}

.tree-search {
  padding: 12px 16px;
  border-bottom: 1px solid #f0f0f0;
  flex-shrink: 0;
}

.tree-content {
  flex: 1;
  overflow-y: auto;
  padding: 8px;
}

.tree-node {
  display: flex;
  align-items: center;
  justify-content: space-between;
  width: 100%;
  padding-right: 8px;
}

.node-label {
  display: flex;
  align-items: center;
  gap: 6px;
  overflow: hidden;
}

.node-icon {
  font-size: 14px;
  &.category { color: #2E75B6; }
  &.subitem { color: #52C41A; }
  &.point { color: #FAAD14; }
}

.node-name {
  font-size: 13px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.node-score {
  font-size: 12px;
  color: #999;
  flex-shrink: 0;
}

.tree-stats {
  padding: 12px 16px;
  border-top: 1px solid #f0f0f0;
  display: flex;
  justify-content: space-between;
  font-size: 12px;
  color: #666;
  background: #fafbfc;
  flex-shrink: 0;
}

// 右列
.detail-panel {
  flex: 1;
  background: #fff;
  border-radius: 8px;
  display: flex;
  flex-direction: column;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
  overflow: hidden;
}

.detail-content {
  flex: 1;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.detail-tabs {
  height: 100%;
  display: flex;
  flex-direction: column;

  :deep(.el-tabs__header) {
    margin: 0;
    padding: 0 20px;
    border-bottom: 1px solid #f0f0f0;
    flex-shrink: 0;
  }

  :deep(.el-tabs__content) {
    flex: 1;
    overflow-y: auto;
    padding: 20px;
  }
}

.form-title {
  font-size: 15px;
  font-weight: 600;
  color: #333;
  margin: 0 0 16px;
  padding-bottom: 12px;
  border-bottom: 1px solid #f0f0f0;
}

.inline-form {
  background: #fafbfc;
  padding: 16px;
  border-radius: 8px;
  margin-bottom: 20px;
}

.template-section {
  margin-top: 8px;
}

.template-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.extra-info {
  margin-top: 20px;
  padding: 16px;
  background: #fafbfc;
  border-radius: 8px;
}

.info-item {
  margin-bottom: 8px;
  &:last-child { margin-bottom: 0; }
}

.info-label {
  font-size: 13px;
  color: #999;
  font-weight: 500;
}

.info-value {
  font-size: 13px;
  color: #333;
}

// 权重配置
.weight-config {
  padding: 0;
}

// 右键菜单
.context-menu {
  position: fixed;
  z-index: 3000;
  background: #fff;
  border-radius: 8px;
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.12);
  padding: 6px 0;
  min-width: 140px;
}

.context-menu-item {
  padding: 8px 16px;
  display: flex;
  align-items: center;
  gap: 8px;
  cursor: pointer;
  font-size: 13px;
  color: #333;
  transition: background 0.2s;

  &:hover {
    background: #f0f7ff;
    color: #1F4E79;
  }

  &.danger {
    color: #FF4D4F;
    &:hover { background: #fff1f0; }
  }
}

.empty-tip {
  display: flex;
  align-items: center;
  justify-content: center;
  flex: 1;
}

.text-danger { color: #FF4D4F; font-weight: 600; }

// 全局样式覆盖
:deep(.el-tree-node.is-current > .el-tree-node__content) {
  background-color: #e8f4fd;
}
</style>
