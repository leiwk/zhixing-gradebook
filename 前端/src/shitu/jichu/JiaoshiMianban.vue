<script setup lang="ts">
import { onMounted, reactive, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus, Refresh, Search } from '@element-plus/icons-vue'
import StatusTag from '../../zujian/ZhuangtaiBiaoqian.vue'
import { http, errorMessage } from '../../jiekou/Qingqiu'
import type { PageResult, Teacher } from '../../Leixing'
import { TITLE_OPTIONS } from '../../gongju/Changliang'

const items = ref<Teacher[]>([])
const total = ref(0)
const page = ref(1)
const size = ref(10)
const loading = ref(false)
const filters = reactive({ keyword: '', status: '' })
const dialogVisible = ref(false)
const saving = ref(false)
const mode = ref<'create' | 'edit'>('create')
const editingId = ref<number | null>(null)
const form = reactive({
  teacherNo: '', name: '', gender: '男', title: '讲师', department: '',
  email: '', phone: '', status: 'ACTIVE',
})

onMounted(load)

async function load() {
  loading.value = true
  try {
    const result = await http.get<PageResult<Teacher>>('/teachers', {
      keyword: filters.keyword.trim(), status: filters.status, page: page.value, size: size.value,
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
    teacherNo: '', name: '', gender: '男', title: '讲师', department: '',
    email: '', phone: '', status: 'ACTIVE',
  })
  dialogVisible.value = true
}

function openEdit(row: Teacher) {
  mode.value = 'edit'
  editingId.value = row.id
  Object.assign(form, {
    teacherNo: row.teacherNo, name: row.name, gender: row.gender, title: row.title,
    department: row.department, email: row.email || '', phone: row.phone || '', status: row.status,
  })
  dialogVisible.value = true
}

async function submit() {
  if (!form.teacherNo.trim() || !form.name.trim() || !form.department.trim() || !form.title.trim()) {
    ElMessage.warning('请完整填写工号、姓名、职称和所属院系')
    return
  }
  saving.value = true
  try {
    const payload = {
      ...form, teacherNo: form.teacherNo.trim(), name: form.name.trim(), department: form.department.trim(),
      email: form.email.trim(), phone: form.phone.trim(),
    }
    if (mode.value === 'create') {
      await http.post('/teachers', payload)
      ElMessage.success('教师创建成功，登录账号为工号，初始密码 Teacher@123')
    } else {
      await http.put(`/teachers/${editingId.value}`, payload)
      ElMessage.success('教师信息已更新')
    }
    dialogVisible.value = false
    await load()
  } catch (error) {
    ElMessage.error(errorMessage(error))
  } finally {
    saving.value = false
  }
}

async function remove(row: Teacher) {
  try {
    await ElMessageBox.confirm(`确定删除教师「${row.name}（${row.teacherNo}）」吗？如已有教学班将无法删除。`, '删除教师', {
      confirmButtonText: '确认删除', cancelButtonText: '取消', type: 'warning',
    })
    await http.del(`/teachers/${row.id}`)
    ElMessage.success('教师已删除')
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
      <el-input v-model="filters.keyword" class="filter-keyword" placeholder="搜索工号、姓名、院系或职称" clearable :prefix-icon="Search" @keyup.enter="applyFilters" @clear="applyFilters" />
      <el-select v-model="filters.status" placeholder="全部状态" clearable style="width: 150px" @change="applyFilters">
        <el-option label="在岗" value="ACTIVE" /><el-option label="停用" value="INACTIVE" />
      </el-select>
      <el-button :icon="Refresh" :loading="loading" @click="applyFilters">查询</el-button>
      <span class="filter-spacer" />
      <span class="table-count">共 {{ total }} 位教师</span>
      <el-button type="primary" :icon="Plus" @click="openCreate">新建教师</el-button>
    </section>

    <section class="table-card">
      <div class="table-wrap">
        <el-table v-loading="loading" :data="items" style="width: 100%">
          <el-table-column label="教师" min-width="150">
            <template #default="{ row }">
              <div class="cell-main">{{ row.name }} <small class="muted">{{ row.gender }}</small></div>
              <div class="cell-sub mono">{{ row.teacherNo }}</div>
            </template>
          </el-table-column>
          <el-table-column label="职称 / 院系" min-width="210">
            <template #default="{ row }">
              <div class="cell-main">{{ row.title }}</div>
              <div class="cell-sub">{{ row.department }}</div>
            </template>
          </el-table-column>
          <el-table-column label="联系方式" min-width="200">
            <template #default="{ row }">
              <div>{{ row.phone || '—' }}</div>
              <div class="cell-sub">{{ row.email || '—' }}</div>
            </template>
          </el-table-column>
          <el-table-column label="状态" width="96">
            <template #default="{ row }"><StatusTag :status="row.status" kind="teacher" /></template>
          </el-table-column>
          <el-table-column label="操作" width="140" fixed="right">
            <template #default="{ row }">
              <div class="table-actions">
                <el-button link type="primary" @click="openEdit(row)">编辑</el-button>
                <el-button link type="danger" @click="remove(row)">删除</el-button>
              </div>
            </template>
          </el-table-column>
          <template #empty><div class="empty-block"><p>没有找到符合条件的教师</p></div></template>
        </el-table>
      </div>
      <div class="pager-row">
        <span>共 {{ total }} 位教师 · 第 {{ page }} 页</span>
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

    <el-dialog v-model="dialogVisible" :title="mode === 'create' ? '新建教师' : '编辑教师'" width="690px" :close-on-click-modal="false">
      <div v-if="mode === 'create'" class="form-hint">保存后将自动生成登录账号（用户名为工号，初始密码 <b>Teacher@123</b>）。</div>
      <div v-else class="form-hint warn">调整状态为“停用”时，对应登录账号会同步停用；如已有教学班，删除操作将被拒绝。</div>
      <el-form label-position="top" @submit.prevent="submit">
        <div class="form-grid">
          <el-form-item label="工号" required><el-input v-model="form.teacherNo" maxlength="24" placeholder="例如：T2019" /></el-form-item>
          <el-form-item label="姓名" required><el-input v-model="form.name" maxlength="40" placeholder="请输入姓名" /></el-form-item>
          <el-form-item label="性别" required>
            <el-radio-group v-model="form.gender"><el-radio value="男">男</el-radio><el-radio value="女">女</el-radio></el-radio-group>
          </el-form-item>
          <el-form-item label="状态" required>
            <el-select v-model="form.status" style="width: 100%"><el-option label="在岗" value="ACTIVE" /><el-option label="停用" value="INACTIVE" /></el-select>
          </el-form-item>
          <el-form-item label="职称" required>
            <el-select v-model="form.title" filterable allow-create default-first-option style="width: 100%">
              <el-option v-for="title in TITLE_OPTIONS" :key="title" :label="title" :value="title" />
            </el-select>
          </el-form-item>
          <el-form-item label="所属院系" required><el-input v-model="form.department" maxlength="60" placeholder="例如：软件工程系" /></el-form-item>
          <el-form-item label="手机号"><el-input v-model="form.phone" maxlength="24" placeholder="选填" /></el-form-item>
          <el-form-item label="邮箱"><el-input v-model="form.email" maxlength="100" placeholder="选填，例如 name@jxust.edu.cn" /></el-form-item>
        </div>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="saving" @click="submit">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>
