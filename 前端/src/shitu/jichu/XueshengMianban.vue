<script setup lang="ts">
import { computed, onMounted, reactive, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus, Refresh, Search } from '@element-plus/icons-vue'
import StatusTag from '../../zujian/ZhuangtaiBiaoqian.vue'
import { http, errorMessage } from '../../jiekou/Qingqiu'
import type { ClassGroup, Major, PageResult, Student } from '../../Leixing'

const items = ref<Student[]>([])
const total = ref(0)
const page = ref(1)
const size = ref(10)
const loading = ref(false)
const majors = ref<Major[]>([])
const classes = ref<ClassGroup[]>([])
const filters = reactive({ keyword: '', majorId: undefined as number | undefined, classId: undefined as number | undefined, status: '' })
const dialogVisible = ref(false)
const saving = ref(false)
const mode = ref<'create' | 'edit'>('create')
const editingId = ref<number | null>(null)
const form = reactive({
  studentNo: '', name: '', gender: '男', majorId: undefined as number | undefined,
  classId: undefined as number | undefined, phone: '', email: '', status: 'ACTIVE',
})

const filterClasses = computed(() => classes.value.filter((item) => !filters.majorId || item.majorId === filters.majorId))
const formClasses = computed(() => classes.value.filter((item) => !form.majorId || item.majorId === form.majorId))

onMounted(async () => {
  try {
    const [majorList, classList] = await Promise.all([http.get<Major[]>('/majors'), http.get<ClassGroup[]>('/classes')])
    majors.value = majorList
    classes.value = classList
    await load()
  } catch (error) {
    ElMessage.error(errorMessage(error))
  }
})

async function load() {
  loading.value = true
  try {
    const result = await http.get<PageResult<Student>>('/students', {
      keyword: filters.keyword.trim(), majorId: filters.majorId, classId: filters.classId,
      status: filters.status, page: page.value, size: size.value,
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

function handleMajorFilterChange() {
  if (filters.classId && !filterClasses.value.some((item) => item.id === filters.classId)) {
    filters.classId = undefined
  }
  applyFilters()
}

function handleFormMajorChange() {
  if (form.classId && !formClasses.value.some((item) => item.id === form.classId)) {
    form.classId = undefined
  }
}

function openCreate() {
  mode.value = 'create'
  editingId.value = null
  Object.assign(form, {
    studentNo: '', name: '', gender: '男', majorId: filters.majorId || majors.value[0]?.id,
    classId: undefined, phone: '', email: '', status: 'ACTIVE',
  })
  dialogVisible.value = true
}

function openEdit(row: Student) {
  mode.value = 'edit'
  editingId.value = row.id
  Object.assign(form, {
    studentNo: row.studentNo, name: row.name, gender: row.gender, majorId: row.majorId,
    classId: row.classId, phone: row.phone || '', email: row.email || '', status: row.status,
  })
  dialogVisible.value = true
}

async function submit() {
  if (!form.studentNo.trim() || !form.name.trim() || !form.majorId || !form.classId) {
    ElMessage.warning('请完整填写学号、姓名、专业和班级')
    return
  }
  saving.value = true
  try {
    const payload = {
      ...form, studentNo: form.studentNo.trim(), name: form.name.trim(), phone: form.phone.trim(),
      email: form.email.trim(),
    }
    if (mode.value === 'create') {
      await http.post('/students', payload)
      ElMessage.success('学生创建成功，登录账号为学号，初始密码 Student@123')
    } else {
      await http.put(`/students/${editingId.value}`, payload)
      ElMessage.success('学生信息已更新')
    }
    dialogVisible.value = false
    await load()
  } catch (error) {
    ElMessage.error(errorMessage(error))
  } finally {
    saving.value = false
  }
}

async function remove(row: Student) {
  try {
    await ElMessageBox.confirm(`确定删除学生「${row.name}（${row.studentNo}）」吗？如已有选课或成绩记录将无法删除。`, '删除学生', {
      confirmButtonText: '确认删除', cancelButtonText: '取消', type: 'warning',
    })
    await http.del(`/students/${row.id}`)
    ElMessage.success('学生已删除')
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
      <el-input v-model="filters.keyword" class="filter-keyword" placeholder="搜索学号、姓名或手机号" clearable :prefix-icon="Search" @keyup.enter="applyFilters" @clear="applyFilters" />
      <el-select v-model="filters.majorId" placeholder="全部专业" clearable @change="handleMajorFilterChange">
        <el-option v-for="major in majors" :key="major.id" :label="major.name" :value="major.id" />
      </el-select>
      <el-select v-model="filters.classId" placeholder="全部班级" clearable @change="applyFilters">
        <el-option v-for="item in filterClasses" :key="item.id" :label="item.name" :value="item.id" />
      </el-select>
      <el-select v-model="filters.status" placeholder="全部学籍状态" clearable style="width: 145px" @change="applyFilters">
        <el-option label="在籍" value="ACTIVE" />
        <el-option label="休学" value="SUSPENDED" />
        <el-option label="已毕业" value="GRADUATED" />
      </el-select>
      <el-button :icon="Refresh" :loading="loading" @click="applyFilters">查询</el-button>
      <span class="filter-spacer" />
      <el-button type="primary" :icon="Plus" @click="openCreate">新建学生</el-button>
    </section>

    <section class="table-card">
      <div class="table-wrap">
        <el-table v-loading="loading" :data="items" style="width: 100%">
          <el-table-column label="学生" min-width="142">
            <template #default="{ row }">
              <div style="display: flex; align-items: center; gap: 9px">
                <span class="student-badge">{{ row.name.slice(0, 1) }}</span>
                <div><div class="cell-main">{{ row.name }}</div><div class="cell-sub">{{ row.gender }}</div></div>
              </div>
            </template>
          </el-table-column>
          <el-table-column label="学号" width="128">
            <template #default="{ row }"><span class="mono">{{ row.studentNo }}</span></template>
          </el-table-column>
          <el-table-column label="专业 / 班级" min-width="230">
            <template #default="{ row }">
              <div class="cell-main">{{ row.className }}</div>
              <div class="cell-sub">{{ row.majorName }} · {{ row.gradeYear }} 级</div>
            </template>
          </el-table-column>
          <el-table-column label="联系方式" min-width="190">
            <template #default="{ row }">
              <div>{{ row.phone || '—' }}</div>
              <div class="cell-sub">{{ row.email || '—' }}</div>
            </template>
          </el-table-column>
          <el-table-column label="学籍状态" width="100">
            <template #default="{ row }"><StatusTag :status="row.status" kind="student" /></template>
          </el-table-column>
          <el-table-column label="操作" width="140" fixed="right">
            <template #default="{ row }">
              <div class="table-actions">
                <el-button link type="primary" @click="openEdit(row)">编辑</el-button>
                <el-button link type="danger" @click="remove(row)">删除</el-button>
              </div>
            </template>
          </el-table-column>
          <template #empty><div class="empty-block"><p>没有找到符合条件的学生记录</p></div></template>
        </el-table>
      </div>
      <div class="pager-row">
        <span>共 {{ total }} 名学生 · 第 {{ page }} 页</span>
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

    <el-dialog v-model="dialogVisible" :title="mode === 'create' ? '新建学生' : '编辑学生'" width="690px" :close-on-click-modal="false">
      <div v-if="mode === 'create'" class="form-hint">保存后将自动生成登录账号（用户名为学号，初始密码 <b>Student@123</b>），并加入当前学期该行政班尚在草稿阶段的教学班。</div>
      <div v-else class="form-hint warn">已有选课或成绩记录的学生不能变更专业或班级；调整学籍状态时，对应登录账号的启用状态会同步更新。</div>
      <el-form label-position="top" @submit.prevent="submit">
        <div class="form-grid">
          <el-form-item label="学号" required><el-input v-model="form.studentNo" maxlength="24" placeholder="例如：2026010101" /></el-form-item>
          <el-form-item label="姓名" required><el-input v-model="form.name" maxlength="40" placeholder="请输入姓名" /></el-form-item>
          <el-form-item label="性别" required>
            <el-radio-group v-model="form.gender"><el-radio value="男">男</el-radio><el-radio value="女">女</el-radio></el-radio-group>
          </el-form-item>
          <el-form-item label="学籍状态" required>
            <el-select v-model="form.status" style="width: 100%">
              <el-option label="在籍" value="ACTIVE" /><el-option label="休学" value="SUSPENDED" /><el-option label="已毕业" value="GRADUATED" />
            </el-select>
          </el-form-item>
          <el-form-item label="专业" required>
            <el-select v-model="form.majorId" placeholder="请选择专业" style="width: 100%" @change="handleFormMajorChange">
              <el-option v-for="major in majors" :key="major.id" :label="major.name" :value="major.id" />
            </el-select>
          </el-form-item>
          <el-form-item label="班级" required>
            <el-select v-model="form.classId" placeholder="请选择班级" style="width: 100%">
              <el-option v-for="item in formClasses" :key="item.id" :label="item.name" :value="item.id" />
            </el-select>
          </el-form-item>
          <el-form-item label="手机号"><el-input v-model="form.phone" maxlength="24" placeholder="选填" /></el-form-item>
          <el-form-item label="邮箱"><el-input v-model="form.email" maxlength="100" placeholder="选填，例如 name@stu.jxust.edu.cn" /></el-form-item>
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
.student-badge {
  display: grid;
  width: 30px;
  height: 30px;
  flex: 0 0 30px;
  place-items: center;
  border-radius: 9px;
  color: #2c6d5b;
  background: #e8f2ee;
  font-family: var(--font-serif);
  font-size: 14px;
}
</style>
