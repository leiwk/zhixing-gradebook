<script setup lang="ts">
import { onMounted, reactive, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus, Refresh, Search } from '@element-plus/icons-vue'
import { http, errorMessage } from '../../jiekou/Qingqiu'
import type { ClassGroup, Major } from '../../Leixing'

const items = ref<ClassGroup[]>([])
const majors = ref<Major[]>([])
const loading = ref(false)
const dialogVisible = ref(false)
const saving = ref(false)
const mode = ref<'create' | 'edit'>('create')
const editingId = ref<number | null>(null)
const gradeYearOptions = [2022, 2023, 2024, 2025, 2026, 2027, 2028, 2029]
const filters = reactive({ keyword: '', majorId: undefined as number | undefined, gradeYear: undefined as number | undefined })
const form = reactive({ code: '', name: '', majorId: undefined as number | undefined, gradeYear: 2026, counselor: '' })

onMounted(async () => {
  try {
    majors.value = await http.get<Major[]>('/majors')
    await load()
  } catch (error) {
    ElMessage.error(errorMessage(error))
  }
})

async function load() {
  loading.value = true
  try {
    items.value = await http.get<ClassGroup[]>('/classes', {
      keyword: filters.keyword.trim(),
      majorId: filters.majorId,
      gradeYear: filters.gradeYear,
    })
  } catch (error) {
    ElMessage.error(errorMessage(error))
  } finally {
    loading.value = false
  }
}

function openCreate() {
  mode.value = 'create'
  editingId.value = null
  Object.assign(form, { code: '', name: '', majorId: filters.majorId || majors.value[0]?.id, gradeYear: 2026, counselor: '' })
  dialogVisible.value = true
}

function openEdit(row: ClassGroup) {
  mode.value = 'edit'
  editingId.value = row.id
  Object.assign(form, { code: row.code, name: row.name, majorId: row.majorId, gradeYear: row.gradeYear, counselor: row.counselor || '' })
  dialogVisible.value = true
}

async function submit() {
  if (!form.code.trim() || !form.name.trim() || !form.majorId || !form.gradeYear) {
    ElMessage.warning('请完整填写班级代码、名称、专业和年级')
    return
  }
  saving.value = true
  try {
    const payload = { ...form, code: form.code.trim(), name: form.name.trim(), counselor: form.counselor.trim() }
    if (mode.value === 'create') {
      await http.post('/classes', payload)
      ElMessage.success('班级创建成功')
    } else {
      await http.put(`/classes/${editingId.value}`, payload)
      ElMessage.success('班级信息已更新')
    }
    dialogVisible.value = false
    await load()
  } catch (error) {
    ElMessage.error(errorMessage(error))
  } finally {
    saving.value = false
  }
}

async function remove(row: ClassGroup) {
  try {
    await ElMessageBox.confirm(`确定删除班级「${row.name}」吗？删除前需确保该班级没有学生和教学班。`, '删除班级', {
      confirmButtonText: '确认删除', cancelButtonText: '取消', type: 'warning',
    })
    await http.del(`/classes/${row.id}`)
    ElMessage.success('班级已删除')
    await load()
  } catch (error) {
    if (error !== 'cancel' && error !== 'close') ElMessage.error(errorMessage(error))
  }
}
</script>

<template>
  <div>
    <section class="filter-bar">
      <el-input v-model="filters.keyword" class="filter-keyword" placeholder="搜索班级代码、名称或辅导员" clearable :prefix-icon="Search" @keyup.enter="load" @clear="load" />
      <el-select v-model="filters.majorId" placeholder="全部专业" clearable @change="load">
        <el-option v-for="major in majors" :key="major.id" :label="major.name" :value="major.id" />
      </el-select>
      <el-select v-model="filters.gradeYear" placeholder="全部年级" clearable style="width: 140px" @change="load">
        <el-option v-for="year in gradeYearOptions" :key="year" :label="`${year} 级`" :value="year" />
      </el-select>
      <el-button :icon="Refresh" :loading="loading" @click="load">查询</el-button>
      <span class="filter-spacer" />
      <span class="table-count">共 {{ items.length }} 个班级</span>
      <el-button type="primary" :icon="Plus" @click="openCreate">新建班级</el-button>
    </section>

    <section class="table-card">
      <div class="table-wrap">
        <el-table v-loading="loading" :data="items" style="width: 100%">
          <el-table-column label="班级代码" width="125">
            <template #default="{ row }"><span class="code-badge">{{ row.code }}</span></template>
          </el-table-column>
          <el-table-column label="班级名称" min-width="190">
            <template #default="{ row }"><span class="cell-main">{{ row.name }}</span></template>
          </el-table-column>
          <el-table-column prop="majorName" label="所属专业" min-width="160" />
          <el-table-column label="年级" width="92" align="center">
            <template #default="{ row }">{{ row.gradeYear }} 级</template>
          </el-table-column>
          <el-table-column prop="counselor" label="辅导员" width="110" />
          <el-table-column label="学生数" width="88" align="center">
            <template #default="{ row }">{{ row.studentCount }} 人</template>
          </el-table-column>
          <el-table-column label="操作" width="140" fixed="right">
            <template #default="{ row }">
              <div class="table-actions">
                <el-button link type="primary" @click="openEdit(row)">编辑</el-button>
                <el-button link type="danger" @click="remove(row)">删除</el-button>
              </div>
            </template>
          </el-table-column>
          <template #empty><div class="empty-block"><p>暂无符合条件的班级</p></div></template>
        </el-table>
      </div>
    </section>

    <el-dialog v-model="dialogVisible" :title="mode === 'create' ? '新建班级' : '编辑班级'" width="620px" :close-on-click-modal="false">
      <div v-if="mode === 'edit'" class="form-hint">若班级已有学生，则不能修改所属专业或年级；如需调整，请先处理学生档案。</div>
      <el-form label-position="top" @submit.prevent="submit">
        <div class="form-grid">
          <el-form-item label="班级代码" required>
            <el-input v-model="form.code" maxlength="24" placeholder="例如：SE2601" />
          </el-form-item>
          <el-form-item label="年级" required>
            <el-select v-model="form.gradeYear" style="width: 100%">
              <el-option v-for="year in gradeYearOptions" :key="year" :label="`${year} 级`" :value="year" />
            </el-select>
          </el-form-item>
          <el-form-item label="班级名称" required class="span-2">
            <el-input v-model="form.name" maxlength="80" placeholder="例如：软件工程2026级01班" />
          </el-form-item>
          <el-form-item label="所属专业" required>
            <el-select v-model="form.majorId" placeholder="请选择专业" style="width: 100%">
              <el-option v-for="major in majors" :key="major.id" :label="major.name" :value="major.id" />
            </el-select>
          </el-form-item>
          <el-form-item label="辅导员">
            <el-input v-model="form.counselor" maxlength="40" placeholder="选填" />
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
