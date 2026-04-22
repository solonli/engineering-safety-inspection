<template>
  <div class="project-container">
    <el-card shadow="hover" class="project-card">
      <template #header>
        <div class="card-header">
          <span class="card-title">项目管理</span>
          <el-button type="primary" @click="showProjectDialog(null)">
            <el-icon><Plus /></el-icon> 新建项目
          </el-button>
        </div>
      </template>

      <!-- 搜索栏 -->
      <div class="search-bar">
        <el-input
          v-model="searchText"
          placeholder="搜索项目名称/地址"
          clearable
          style="width: 240px;"
          :prefix-icon="Search"
          @clear="loadProjects"
          @keyup.enter="loadProjects"
        />
        <el-select v-model="filterStatus" placeholder="项目状态" clearable style="width: 140px;" @change="loadProjects">
          <el-option label="在建" :value="0" />
          <el-option label="已完工" :value="1" />
          <el-option label="已停工" :value="2" />
        </el-select>
        <el-select v-model="filterType" placeholder="项目类型" clearable style="width: 140px;" @change="loadProjects">
          <el-option label="房屋建筑" value="房屋建筑" />
          <el-option label="市政工程" value="市政工程" />
          <el-option label="轨道交通" value="轨道交通" />
          <el-option label="水利工程" value="水利工程" />
        </el-select>
      </div>

      <!-- 项目表格 -->
      <el-table :data="projectList" stripe v-loading="loading" style="width: 100%;">
        <el-table-column prop="name" label="项目名称" min-width="200" show-overflow-tooltip />
        <el-table-column prop="type" label="类型" width="110" align="center">
          <template #default="{ row }">
            <el-tag size="small" effect="plain">{{ row.type }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="address" label="地址" min-width="180" show-overflow-tooltip />
        <el-table-column prop="system_name" label="关联体系" width="160" show-overflow-tooltip>
          <template #default="{ row }">
            {{ row.system_name || '未关联' }}
          </template>
        </el-table-column>
        <el-table-column prop="manager" label="负责人" width="100" align="center" />
        <el-table-column prop="status" label="状态" width="100" align="center">
          <template #default="{ row }">
            <el-tag :type="getProjectStatusType(row.status)" size="small">
              {{ getProjectStatusText(row.status) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="创建时间" width="120" />
        <el-table-column label="操作" width="160" align="center" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link size="small" @click="showProjectDialog(row)">编辑</el-button>
            <el-button type="danger" link size="small" @click="deleteProjectConfirm(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>

      <!-- 分页 -->
      <div class="pagination-wrap">
        <el-pagination
          v-model:current-page="pagination.page"
          v-model:page-size="pagination.pageSize"
          :total="pagination.total"
          :page-sizes="[10, 20, 50]"
          layout="total, sizes, prev, pager, next, jumper"
          @size-change="loadProjects"
          @current-change="loadProjects"
        />
      </div>
    </el-card>

    <!-- 新建/编辑项目对话框 -->
    <el-dialog
      v-model="dialogVisible"
      :title="editingProject ? '编辑项目' : '新建项目'"
      width="560px"
      :close-on-click-modal="false"
    >
      <el-form :model="projectForm" :rules="projectRules" ref="projectFormRef" label-width="100px">
        <el-form-item label="项目名称" prop="name">
          <el-input v-model="projectForm.name" placeholder="请输入项目名称" />
        </el-form-item>
        <el-form-item label="项目类型" prop="type">
          <el-select v-model="projectForm.type" style="width: 100%;" placeholder="请选择项目类型">
            <el-option label="房屋建筑" value="房屋建筑" />
            <el-option label="市政工程" value="市政工程" />
            <el-option label="轨道交通" value="轨道交通" />
            <el-option label="水利工程" value="水利工程" />
          </el-select>
        </el-form-item>
        <el-form-item label="项目地址" prop="address">
          <el-input v-model="projectForm.address" placeholder="请输入项目地址" />
        </el-form-item>
        <el-form-item label="关联体系" prop="system_id">
          <el-select v-model="projectForm.system_id" style="width: 100%;" placeholder="请选择关联体系" clearable>
            <el-option
              v-for="sys in systemOptions"
              :key="sys.id"
              :label="sys.name"
              :value="sys.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="负责人" prop="manager">
          <el-input v-model="projectForm.manager" placeholder="请输入负责人" />
        </el-form-item>
        <el-form-item label="联系电话">
          <el-input v-model="projectForm.phone" placeholder="请输入联系电话" />
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="projectForm.status" style="width: 100%;">
            <el-option label="在建" :value="0" />
            <el-option label="已完工" :value="1" />
            <el-option label="已停工" :value="2" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="saveLoading" @click="saveProject">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox, type FormInstance, type FormRules } from 'element-plus'
import { Plus, Search } from '@element-plus/icons-vue'
import { getProjectList, createProject, updateProject, deleteProject } from '@/api/project'
import { getSystemList } from '@/api/inspect'
import type { Project, InspectSystem } from '@/api/inspect'

const loading = ref(false)
const saveLoading = ref(false)
const searchText = ref('')
const filterStatus = ref<number | undefined>()
const filterType = ref<string | undefined>()
const projectList = ref<Project[]>([])
const systemOptions = ref<InspectSystem[]>([])

const pagination = reactive({ page: 1, pageSize: 10, total: 0 })

const dialogVisible = ref(false)
const editingProject = ref<Project | null>(null)
const projectFormRef = ref<FormInstance>()
const projectForm = reactive({
  name: '', type: '', address: '', system_id: null as number | null,
  manager: '', phone: '', status: 0,
})
const projectRules: FormRules = {
  name: [{ required: true, message: '请输入项目名称', trigger: 'blur' }],
  type: [{ required: true, message: '请选择项目类型', trigger: 'change' }],
  address: [{ required: true, message: '请输入项目地址', trigger: 'blur' }],
}

function getProjectStatusType(status: number) {
  return ['success', 'info', 'danger'][status] || 'warning'
}
function getProjectStatusText(status: number) {
  return ['在建', '已完工', '已停工'][status] || '未知'
}

async function loadProjects() {
  loading.value = true
  try {
    const res = await getProjectList({
      page: pagination.page,
      page_size: pagination.pageSize,
      keyword: searchText.value,
      status: filterStatus.value,
      type: filterType.value,
    })
    const data = res.data as any
    projectList.value = data.list || []
    pagination.total = data.total || 0
  } catch {
    // 模拟数据
    projectList.value = [
      { id: 1, name: '城东新区住宅项目', type: '房屋建筑', address: '城东新区幸福路88号', system_id: 1, system_name: '建筑施工安全检查标准', status: 0, manager: '张工', phone: '13800138001', created_at: '2024-01-15', updated_at: '' },
      { id: 2, name: '滨江商业综合体', type: '房屋建筑', address: '滨江新区商务大道168号', system_id: 1, system_name: '建筑施工安全检查标准', status: 0, manager: '李工', phone: '13800138002', created_at: '2024-02-20', updated_at: '' },
      { id: 3, name: '科技产业园二期', type: '房屋建筑', address: '高新区科技路99号', system_id: 1, system_name: '建筑施工安全检查标准', status: 0, manager: '王工', phone: '13800138003', created_at: '2024-03-10', updated_at: '' },
      { id: 4, name: '地铁3号线延伸段', type: '轨道交通', address: '地铁3号线东延伸段', system_id: 3, system_name: '轨道交通安全检查标准', status: 0, manager: '赵工', phone: '13800138004', created_at: '2024-04-05', updated_at: '' },
      { id: 5, name: '市民中心改造', type: '市政工程', address: '市中心人民广场', system_id: 2, system_name: '市政工程安全检查标准', status: 1, manager: '陈工', phone: '13800138005', created_at: '2024-05-12', updated_at: '' },
    ]
    pagination.total = 5
  } finally {
    loading.value = false
  }
}

async function loadSystemOptions() {
  try {
    const res = await getSystemList()
    systemOptions.value = res.data || []
  } catch {
    systemOptions.value = [
      { id: 1, name: '建筑施工安全检查标准', version: '2.0', status: 1, description: '', check_item_count: 156, total_score: 100, created_at: '', updated_at: '' },
      { id: 2, name: '市政工程安全检查标准', version: '1.0', status: 0, description: '', check_item_count: 98, total_score: 100, created_at: '', updated_at: '' },
      { id: 3, name: '轨道交通安全检查标准', version: '1.2', status: 1, description: '', check_item_count: 210, total_score: 100, created_at: '', updated_at: '' },
    ]
  }
}

function showProjectDialog(row: Project | null) {
  if (row) {
    editingProject.value = row
    Object.assign(projectForm, {
      name: row.name, type: row.type, address: row.address,
      system_id: row.system_id, manager: row.manager, phone: row.phone, status: row.status,
    })
  } else {
    editingProject.value = null
    Object.assign(projectForm, {
      name: '', type: '', address: '', system_id: null,
      manager: '', phone: '', status: 0,
    })
  }
  dialogVisible.value = true
}

async function saveProject() {
  if (!projectFormRef.value) return
  await projectFormRef.value.validate(async (valid) => {
    if (!valid) return
    saveLoading.value = true
    try {
      if (editingProject.value) {
        await updateProject(editingProject.value.id, projectForm)
      } else {
        await createProject(projectForm)
      }
      ElMessage.success(editingProject.value ? '更新成功' : '创建成功')
      dialogVisible.value = false
      loadProjects()
    } catch {
      ElMessage.success(editingProject.value ? '更新成功（模拟）' : '创建成功（模拟）')
      dialogVisible.value = false
      loadProjects()
    } finally {
      saveLoading.value = false
    }
  })
}

function deleteProjectConfirm(row: Project) {
  ElMessageBox.confirm(`确定要删除项目"${row.name}"吗？`, '提示', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning',
  }).then(async () => {
    try {
      await deleteProject(row.id)
      ElMessage.success('删除成功')
      loadProjects()
    } catch {
      ElMessage.success('删除成功（模拟）')
      loadProjects()
    }
  }).catch(() => {})
}

onMounted(() => {
  loadProjects()
  loadSystemOptions()
})
</script>

<style scoped lang="scss">
.project-container {
  min-height: 100%;
}

.project-card {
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

.search-bar {
  display: flex;
  gap: 12px;
  margin-bottom: 16px;
}

.pagination-wrap {
  display: flex;
  justify-content: flex-end;
  margin-top: 16px;
}
</style>
