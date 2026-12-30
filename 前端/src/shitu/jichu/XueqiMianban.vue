<script setup lang="ts">
import { computed, onMounted, reactive, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Calendar, Plus, Refresh, Search } from '@element-plus/icons-vue'
import StatusTag from '../../zujian/ZhuangtaiBiaoqian.vue'
import { http, errorMessage } from '../../jiekou/Qingqiu'
import type { Semester } from '../../Leixing'
import { dateRange, formatDate } from '../../gongju/Geshihua'

const items = ref<Semester[]>([])
const loading = ref(false)
const keyword = ref('')
const dialogVisible = ref(false)
const saving = ref(false)
const mode = ref<'create' | 'edit'>('create')
const editingId = ref<number | null>(null)
const form = reactive({
  code: '', name: '', academicYear: '', term: 1,
  startDate: '', endDate: '', status: 'PLANNED',
})

const filtered = computed(() => {
  const kw = keyword.value.trim().toLowerCase()
  return items.value.filter((item) => !kw || item.name.toLowerCase().includes(kw)
    || item.code.toLowerCase().includes(kw) || item.academicYear.toLowerCase().includes(kw))
})

onMounted(load)

async function load() {
  loading.value = true
  try {
    items.value = await http.get<Semester[]>('/semesters')
  } catch (error) {
    ElMessage.error(errorMessage(error))
  } finally {
    loading.value = false
  }
}

function openCreate() {
  mode.value = 'create'
  editingId.value = null
  Object.assign(form, {
    code: '', name: '', academicYear: '2026-2027', term: 2,
    startDate: '', endDate: '', status: 'PLANNED',
  })
  dialogVisible.value = true
}

function openEdit(row: Semester) {
  mode.value = 'edit'
  editingId.value = row.id
  Object.assign(form, {
    code: row.code, name: row.name, academicYear: row.academicYear, term: row.term,
    startDate: row.startDate, endDate: row.endDate, status: row.status,
  })
  dialogVisible.value = true
}

async function submit() {
  if (!form.code.trim() || !form.name.trim() || !form.academicYear.trim() || !form.startDate || !form.endDate) {
    ElMessage.warning('请完整填写学期代码、名称、学年与起止日期')
    return
  }
  if (form.startDate >= form.endDate) {
    ElMessage.warning('学期结束日期必须晚于开始日期')
    return
  }
  saving.value = true
  try {
    const payload = { ...form, code: form.code.trim(), name: form.name.trim(), academicYear: form.academicYear.trim() }
    if (mode.value === 'create') {
      await http.post('/semesters', payload)
      ElMessage.success('学期创建成功')
    } else {
      await http.put(`/semesters/${editingId.value}`, payload)
      ElMessage.success('学期信息已更新')
    }
    dialogVisible.value = false
    await load()
  } catch (error) {
    ElMessage.error(errorMessage(error))
  } finally {
    saving.value = false
  }
}

async function setCurrent(row: Semester) {
  if (row.current) return
  try {
    await ElMessageBox.confirm(`将「${row.name}」设为当前学期吗？教学班默认筛选、工作台统计等将以该学期为准。`, '设置当前学期', {
      confirmButtonText: '设为当前学期', cancelButtonText: '取消', type: 'warning',
    })
    await http.put(`/semesters/${row.id}/current`)
    ElMessage.success('当前学期已切换')
    await load()
  } catch (error) {
    if (error !== 'cancel' && error !== 'close') ElMessage.error(errorMessage(error))
  }
}

async function remove(row: Semester) {
  try {
    await ElMessageBox.confirm(`确定删除学期「${row.name}」吗？当前学期或已有教学班的学期不能删除。`, '删除学期', {
      confirmButtonText: '确认删除', cancelButtonText: '取消', type: 'warning',
    })
    await http.del(`/semesters/${row.id}`)
    ElMessage.success('学期已删除')
    await load()
  } catch (error) {
    if (error !== 'cancel' && error !== 'close') ElMessage.error(errorMessage(error))
  }
}
</script>

<template>
  <div>
    <section class="filter-bar">
      <el-input v-model="keyword" class="filter-keyword" placeholder="搜索学期代码、名称或学年" clearable :prefix-icon="Search" />
      <el-button :icon="Refresh" :loading="loading" @click="load">刷新</el-button>
      <span class="filter-spacer" />
      <span class="table-count">共 {{ filtered.length }} 个学期</span>
      <el-button type="primary" :icon="Plus" @click="openCreate">新建学期</el-button>
    </section>

    <section class="table-card">
      <div class="table-wrap">
        <el-table v-loading="loading" :data="filtered" style="width: 100%">
          <el-table-column label="学期" min-width="235">
            <template #default="{ row }">
              <div class="cell-main">
                {{ row.name }}
                <span v-if="row.current" class="current-badge">当前学期</span>
              </div>
              <div class="cell-sub"><span class="mono">{{ row.code }}</span> · {{ row.academicYear }} 学年 · 第 {{ row.term }} 学期</div>
            </template>
          </el-table-column>
          <el-table-column label="教学周" min-width="195">
            <template #default="{ row }">
              <div class="date-line"><el-icon><Calendar /></el-icon>{{ dateRange(row.startDate, row.endDate) }}</div>
              <div class="cell-sub">起止日期</div>
            </template>
          </el-table-column>
          <el-table-column label="教学班数" width="100" align="center">
            <template #default="{ row }">{{ row.offeringCount }} 个</template>
          </el-table-column>
          <el-table-column label="状态" width="100">
            <template #default="{ row }"><StatusTag :status="row.status" kind="semester" /></template>
          </el-table-column>
          <el-table-column label="操作" width="220" fixed="right">
            <template #default="{ row }">
              <div class="table-actions">
                <el-button v-if="!row.current && row.status !== 'FINISHED'" link type="primary" @click="setCurrent(row)">设为当前</el-button>
                <el-button link type="primary" @click="openEdit(row)">编辑</el-button>
                <el-button link type="danger" :disabled="row.current" @click="remove(row)">删除</el-button>
              </div>
            </template>
          </el-table-column>
        </el-table>
      </div>
    </section>

    <el-dialog v-model="dialogVisible" :title="mode === 'create' ? '新建学期' : '编辑学期'" width="670px" :close-on-click-modal="false">
      <div v-if="mode === 'edit'" class="form-hint warn">当前学期必须保持“进行中”状态；如需切换，请先将其他学期设为当前学期。</div>
      <el-form label-position="top" @submit.prevent="submit">
        <div class="form-grid">
          <el-form-item label="学期代码" required><el-input v-model="form.code" maxlength="24" placeholder="例如：2026-2027-2" /></el-form-item>
          <el-form-item label="学年" required><el-input v-model="form.academicYear" maxlength="16" placeholder="例如：2026-2027" /></el-form-item>
          <el-form-item label="学期名称" required class="span-2"><el-input v-model="form.name" maxlength="80" placeholder="例如：2026-2027学年第二学期" /></el-form-item>
          <el-form-item label="学期序号" required>
            <el-select v-model="form.term" style="width: 100%"><el-option label="第一学期" :value="1" /><el-option label="第二学期" :value="2" /></el-select>
          </el-form-item>
          <el-form-item label="学期状态" required>
            <el-select v-model="form.status" style="width: 100%">
              <el-option label="未开始" value="PLANNED" /><el-option label="进行中" value="ACTIVE" /><el-option label="已结束" value="FINISHED" />
            </el-select>
          </el-form-item>
          <el-form-item label="开始日期" required>
            <el-date-picker v-model="form.startDate" type="date" value-format="YYYY-MM-DD" format="YYYY-MM-DD" placeholder="选择开始日期" style="width: 100%" />
          </el-form-item>
          <el-form-item label="结束日期" required>
            <el-date-picker v-model="form.endDate" type="date" value-format="YYYY-MM-DD" format="YYYY-MM-DD" placeholder="选择结束日期" style="width: 100%" />
          </el-form-item>
        </div>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="saving" @click="submit">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<style scoped>
.current-badge {
  display: inline-block;
  margin-left: 7px;
  padding: 2px 7px;
  border-radius: 6px;
  color: #266957;
  background: #e4f1ec;
  font-size: 10px;
  font-weight: 500;
  vertical-align: middle;
}

.date-line {
  display: flex;
  align-items: center;
  gap: 5px;
  color: var(--text-2);
  font-size: 12px;
  line-height: 1.5;
}

.date-line .el-icon {
  color: var(--gold);
}
</style>
