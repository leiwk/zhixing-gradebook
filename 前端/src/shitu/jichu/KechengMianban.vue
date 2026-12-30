<script setup lang="ts">
import { computed, onMounted, reactive, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus, Refresh, Search } from '@element-plus/icons-vue'
import { http, errorMessage } from '../../jiekou/Qingqiu'
import type { Course, PageResult } from '../../Leixing'
import { ASSESSMENT_LABELS, ASSESSMENT_OPTIONS, CATEGORY_LABELS, CATEGORY_OPTIONS } from '../../gongju/Changliang'

const items = ref<Course[]>([])
const total = ref(0)
const page = ref(1)
const size = ref(10)
const loading = ref(false)
const filters = reactive({ keyword: '', category: '', status: '' })
const dialogVisible = ref(false)
const saving = ref(false)
const mode = ref<'create' | 'edit'>('create')
const editingId = ref<number | null>(null)
const form = reactive({
  code: '', name: '', category: 'CORE', credits: 3.0, hours: 48,
  assessmentType: 'EXAM', department: '', usualWeight: 30, midtermWeight: 20,
  finalWeight: 50, description: '',
})
const weightTotal = computed(() => Number(form.usualWeight || 0) + Number(form.midtermWeight || 0) + Number(form.finalWeight || 0))

onMounted(load)

async function load() {
  loading.value = true
  try {
    const result = await http.get<PageResult<Course>>('/courses', {
      keyword: filters.keyword.trim(), category: filters.category, status: filters.status,
      page: page.value, size: size.value,
    })
    items.value = result.items
    total.value = result.total
  } catch (error) {
    ElMessage.error(errorMessage(error))
  } finally {
    loading.value = false
  }
}

function applyFilters() {
  page.value = 1
  load()
}

function openCreate() {
  mode.value = 'create'
  editingId.value = null
  Object.assign(form, {
    code: '', name: '', category: 'CORE', credits: 3.0, hours: 48,
    assessmentType: 'EXAM', department: '', usualWeight: 30, midtermWeight: 20,
    finalWeight: 50, description: '',
  })
  dialogVisible.value = true
}

function openEdit(row: Course) {
  mode.value = 'edit'
  editingId.value = row.id
  Object.assign(form, {
    code: row.code, name: row.name, category: row.category, credits: Number(row.credits),
    hours: row.hours, assessmentType: row.assessmentType, department: row.department,
    usualWeight: row.usualWeight, midtermWeight: row.midtermWeight, finalWeight: row.finalWeight,
    description: row.description || '',
  })
  dialogVisible.value = true
}

async function submit() {
  if (!form.code.trim() || !form.name.trim() || !form.department.trim()) {
    ElMessage.warning('请完整填写课程代码、课程名称和开课院系')
    return
  }
  if (weightTotal.value !== 100) {
    ElMessage.warning('平时、期中、期末三项成绩权重之和必须为 100%')
    return
  }
  saving.value = true
  try {
    const payload = {
      ...form, code: form.code.trim(), name: form.name.trim(), department: form.department.trim(),
      description: form.description.trim(), credits: Number(form.credits),
    }
    if (mode.value === 'create') {
      await http.post('/courses', payload)
      ElMessage.success('课程创建成功')
    } else {
      await http.put(`/courses/${editingId.value}`, payload)
      ElMessage.success('课程信息已更新')
    }
    dialogVisible.value = false
    await load()
  } catch (error) {
    ElMessage.error(errorMessage(error))
  } finally {
    saving.value = false
  }
}

async function remove(row: Course) {
  try {
    await ElMessageBox.confirm(`确定删除课程「${row.name}（${row.code}）」吗？如已有教学班将无法删除。`, '删除课程', {
      confirmButtonText: '确认删除', cancelButtonText: '取消', type: 'warning',
    })
    await http.del(`/courses/${row.id}`)
    ElMessage.success('课程已删除')
    if (items.value.length === 1 && page.value > 1) page.value -= 1
    await load()
  } catch (error) {
    if (error !== 'cancel' && error !== 'close') ElMessage.error(errorMessage(error))
  }
}

function handleSizeChange(value: number) {
  size.value = value
  page.value = 1
  load()
}
</script>

<template>
  <div>
    <section class="filter-bar">
      <el-input v-model="filters.keyword" class="filter-keyword" placeholder="搜索课程代码、名称或开课院系" clearable :prefix-icon="Search" @keyup.enter="applyFilters" @clear="applyFilters" />
      <el-select v-model="filters.category" placeholder="全部类别" clearable @change="applyFilters">
        <el-option v-for="item in CATEGORY_OPTIONS" :key="item.value" :label="item.label" :value="item.value" />
      </el-select>
      <el-button :icon="Refresh" :loading="loading" @click="applyFilters">查询</el-button>
      <span class="filter-spacer" />
      <span class="table-count">共 {{ total }} 门课程</span>
      <el-button type="primary" :icon="Plus" @click="openCreate">新建课程</el-button>
    </section>

    <section class="table-card">
      <div class="table-wrap">
        <el-table v-loading="loading" :data="items" style="width: 100%">
          <el-table-column label="课程" min-width="218">
            <template #default="{ row }">
              <div class="cell-main">{{ row.name }}</div>
              <div class="cell-sub"><span class="mono">{{ row.code }}</span> · {{ row.department }}</div>
            </template>
          </el-table-column>
          <el-table-column label="类别" width="106">
            <template #default="{ row }"><span class="pill-soft">{{ CATEGORY_LABELS[row.category] || row.category }}</span></template>
          </el-table-column>
          <el-table-column label="学分 / 学时" width="112" align="center">
            <template #default="{ row }"><b>{{ row.credits }}</b> 学分<div class="cell-sub">{{ row.hours }} 学时</div></template>
          </el-table-column>
          <el-table-column label="考核方式" width="95" align="center">
            <template #default="{ row }">{{ ASSESSMENT_LABELS[row.assessmentType] || row.assessmentType }}</template>
          </el-table-column>
          <el-table-column label="成绩构成" min-width="158">
            <template #default="{ row }">
              <span class="weight-text">平时 {{ row.usualWeight }}%</span>
              <span class="weight-text">期中 {{ row.midtermWeight }}%</span>
              <span class="weight-text">期末 {{ row.finalWeight }}%</span>
            </template>
          </el-table-column>
          <el-table-column label="操作" width="140" fixed="right">
            <template #default="{ row }">
              <div class="table-actions">
                <el-button link type="primary" @click="openEdit(row)">编辑</el-button>
                <el-button link type="danger" @click="remove(row)">删除</el-button>
              </div>
            </template>
          </el-table-column>
          <template #empty><div class="empty-block"><p>没有找到符合条件的课程</p></div></template>
        </el-table>
      </div>
      <div class="pager-row">
        <span>共 {{ total }} 门课程 · 第 {{ page }} 页</span>
        <el-pagination
          v-model:current-page="page"
          v-model:page-size="size"
          background
          layout="sizes, prev, pager, next"
          :page-sizes="[10, 20, 50]"
          :total="total"
          @current-change="load"
          @size-change="handleSizeChange"
        />
      </div>
    </section>

    <el-dialog v-model="dialogVisible" :title="mode === 'create' ? '新建课程' : '编辑课程'" width="760px" :close-on-click-modal="false">
      <div v-if="mode === 'edit'" class="form-hint warn">已有教学班的课程不允许修改学分或成绩权重，以免历史成绩计算口径发生变化；课程名称、院系与描述仍可维护。</div>
      <div v-else class="form-hint">成绩权重用于自动计算总评：总评 = 平时 × 权重 + 期中 × 权重 + 期末 × 权重，三项权重之和必须为 100%。未设置权重的分项不参与计算。</div>
      <el-form label-position="top" @submit.prevent="submit">
        <div class="form-grid">
          <el-form-item label="课程代码" required><el-input v-model="form.code" maxlength="24" placeholder="例如：SE210" /></el-form-item>
          <el-form-item label="课程名称" required><el-input v-model="form.name" maxlength="80" placeholder="请输入课程名称" /></el-form-item>
          <el-form-item label="课程类别" required>
            <el-select v-model="form.category" style="width: 100%">
              <el-option v-for="item in CATEGORY_OPTIONS" :key="item.value" :label="item.label" :value="item.value" />
            </el-select>
          </el-form-item>
          <el-form-item label="考核方式" required>
            <el-select v-model="form.assessmentType" style="width: 100%">
              <el-option v-for="item in ASSESSMENT_OPTIONS" :key="item.value" :label="item.label" :value="item.value" />
            </el-select>
          </el-form-item>
          <el-form-item label="学分" required>
            <el-input-number v-model="form.credits" :min="0.5" :max="20" :step="0.5" :precision="1" controls-position="right" style="width: 100%" />
          </el-form-item>
          <el-form-item label="学时" required>
            <el-input-number v-model="form.hours" :min="8" :max="200" :step="8" controls-position="right" style="width: 100%" />
          </el-form-item>
          <el-form-item label="开课院系" required class="span-2">
            <el-input v-model="form.department" maxlength="60" placeholder="例如：软件工程系" />
          </el-form-item>
        </div>
        <div class="weight-editor">
          <div class="weight-editor-head">
            <span>成绩权重设置</span>
            <b :class="{ bad: weightTotal !== 100 }">合计 {{ weightTotal }}%</b>
          </div>
          <div class="weight-inputs">
            <label><span>平时成绩</span><el-input-number v-model="form.usualWeight" :min="0" :max="100" :step="5" controls-position="right" style="width: 100%" /><small>%</small></label>
            <label><span>期中成绩</span><el-input-number v-model="form.midtermWeight" :min="0" :max="100" :step="5" controls-position="right" style="width: 100%" /><small>%</small></label>
            <label><span>期末成绩</span><el-input-number v-model="form.finalWeight" :min="0" :max="100" :step="5" controls-position="right" style="width: 100%" /><small>%</small></label>
          </div>
          <p v-if="weightTotal !== 100" class="weight-warning">三项权重之和须为 100%，当前相差 {{ Math.abs(100 - weightTotal) }}%。</p>
        </div>
        <el-form-item label="课程简介">
          <el-input v-model="form.description" type="textarea" :rows="2" maxlength="300" show-word-limit placeholder="简要说明课程内容与教学特色（选填）" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="saving" :disabled="weightTotal !== 100" @click="submit">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<style scoped>
.weight-text {
  display: inline-block;
  margin: 1px 3px 1px 0;
  padding: 2px 6px;
  border-radius: 5px;
  color: #576d65;
  background: #f1f5f3;
  font-size: 10px;
  white-space: nowrap;
}

.weight-editor {
  margin-bottom: 17px;
  padding: 15px 16px 12px;
  border: 1px solid #e7e1d5;
  border-radius: 12px;
  background: #fbf9f4;
}

.weight-editor-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 11px;
  color: var(--text-2);
  font-size: 13px;
  font-weight: 600;
}

.weight-editor-head b {
  padding: 3px 9px;
  border-radius: 99px;
  color: #276b59;
  background: #e4f1ec;
  font-size: 11px;
  font-weight: 600;
}

.weight-editor-head b.bad {
  color: #a1453b;
  background: #fbeae6;
}

.weight-inputs {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 13px;
}

.weight-inputs label {
  position: relative;
  display: block;
}

.weight-inputs span {
  display: block;
  margin-bottom: 5px;
  color: var(--muted);
  font-size: 11px;
}

.weight-inputs small {
  position: absolute;
  right: 32px;
  bottom: 9px;
  color: var(--muted);
  font-size: 11px;
}

.weight-warning {
  margin: 9px 0 0;
  color: var(--danger);
  font-size: 11px;
}

@media (max-width: 640px) {
  .weight-inputs {
    grid-template-columns: 1fr;
  }
}
</style>
