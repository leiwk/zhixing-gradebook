<script setup lang="ts">
import { computed, onMounted, reactive, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus, Refresh, Search } from '@element-plus/icons-vue'
import { http, errorMessage } from '../../jiekou/Qingqiu'
import type { Major } from '../../Leixing'
import { DEGREE_OPTIONS } from '../../gongju/Changliang'

const items = ref<Major[]>([])
const loading = ref(false)
const keyword = ref('')
const dialogVisible = ref(false)
const saving = ref(false)
const mode = ref<'create' | 'edit'>('create')
const editingId = ref<number | null>(null)
const form = reactive({ code: '', name: '', degree: '工学', duration: 4 })

const filtered = computed(() => {
  const kw = keyword.value.trim().toLowerCase()
  return items.value.filter((item) => !kw || item.code.toLowerCase().includes(kw)
    || item.name.toLowerCase().includes(kw) || item.degree.toLowerCase().includes(kw))
})

onMounted(load)

async function load() {
  loading.value = true
  try {
    items.value = await http.get<Major[]>('/majors')
  } catch (error) {
    ElMessage.error(errorMessage(error))
  } finally {
    loading.value = false
  }
}

function resetForm() {
  Object.assign(form, { code: '', name: '', degree: '工学', duration: 4 })
}

function openCreate() {
  mode.value = 'create'
  editingId.value = null
  resetForm()
  dialogVisible.value = true
}

function openEdit(row: Major) {
  mode.value = 'edit'
  editingId.value = row.id
  Object.assign(form, { code: row.code, name: row.name, degree: row.degree, duration: row.duration })
  dialogVisible.value = true
}

async function submit() {
  if (!form.code.trim() || !form.name.trim()) {
    ElMessage.warning('请填写专业代码和专业名称')
    return
  }
  saving.value = true
  try {
    const payload = { ...form, code: form.code.trim(), name: form.name.trim() }
    if (mode.value === 'create') {
      await http.post('/majors', payload)
      ElMessage.success('专业创建成功')
    } else {
      await http.put(`/majors/${editingId.value}`, payload)
      ElMessage.success('专业信息已更新')
    }
    dialogVisible.value = false
    await load()
  } catch (error) {
    ElMessage.error(errorMessage(error))
  } finally {
    saving.value = false
  }
}

async function remove(row: Major) {
  try {
    await ElMessageBox.confirm(`确定删除专业「${row.name}」吗？删除前需先移除其下全部班级。`, '删除专业', {
      confirmButtonText: '确认删除', cancelButtonText: '取消', type: 'warning',
    })
    await http.del(`/majors/${row.id}`)
    ElMessage.success('专业已删除')
    await load()
  } catch (error) {
    if (error !== 'cancel' && error !== 'close') ElMessage.error(errorMessage(error))
  }
}
</script>

<template>
  <div>
    <section class="filter-bar">
      <el-input v-model="keyword" class="filter-keyword" placeholder="搜索专业代码、名称或学位" clearable :prefix-icon="Search" />
      <el-button :icon="Refresh" :loading="loading" @click="load">刷新</el-button>
      <span class="filter-spacer" />
      <span class="table-count">共 {{ filtered.length }} 个专业</span>
      <el-button type="primary" :icon="Plus" @click="openCreate">新建专业</el-button>
    </section>

    <section class="table-card">
      <div class="table-wrap">
        <el-table v-loading="loading" :data="filtered" style="width: 100%">
          <el-table-column label="专业代码" width="140">
            <template #default="{ row }"><span class="code-badge">{{ row.code }}</span></template>
          </el-table-column>
          <el-table-column label="专业名称" min-width="210">
            <template #default="{ row }"><span class="cell-main">{{ row.name }}</span></template>
          </el-table-column>
          <el-table-column prop="degree" label="授予学位" width="120" />
          <el-table-column label="学制" width="95" align="center">
            <template #default="{ row }">{{ row.duration }} 年</template>
          </el-table-column>
          <el-table-column prop="classCount" label="班级数" width="95" align="center" />
          <el-table-column prop="studentCount" label="学生数" width="95" align="center" />
          <el-table-column label="操作" width="140" fixed="right">
            <template #default="{ row }">
              <div class="table-actions">
                <el-button link type="primary" @click="openEdit(row)">编辑</el-button>
                <el-button link type="danger" @click="remove(row)">删除</el-button>
              </div>
            </template>
          </el-table-column>
          <template #empty>
            <div class="empty-block"><p>暂无专业数据，点击右上角“新建专业”开始维护。</p></div>
          </template>
        </el-table>
      </div>
    </section>

    <el-dialog v-model="dialogVisible" :title="mode === 'create' ? '新建专业' : '编辑专业'" width="540px" :close-on-click-modal="false">
      <el-form label-position="top" @submit.prevent="submit">
        <div class="form-grid">
          <el-form-item label="专业代码" required>
            <el-input v-model="form.code" maxlength="20" placeholder="例如：SE" />
          </el-form-item>
          <el-form-item label="授予学位" required>
            <el-select v-model="form.degree" style="width: 100%">
              <el-option v-for="item in DEGREE_OPTIONS" :key="item" :label="item" :value="item" />
            </el-select>
          </el-form-item>
          <el-form-item label="专业名称" required class="span-2">
            <el-input v-model="form.name" maxlength="60" placeholder="请输入专业全称" />
          </el-form-item>
          <el-form-item label="学制（年）" required>
            <el-input-number v-model="form.duration" :min="2" :max="8" controls-position="right" style="width: 100%" />
            <div class="form-hint" style="margin-top: 10px; width: 100%">专业代码保存时自动转为大写，且不可重复。</div>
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
