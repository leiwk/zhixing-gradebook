<script setup lang="ts">
import { computed, onMounted, reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { EditPen, Plus, Refresh, Search } from '@element-plus/icons-vue'
import PageHeader from '../zujian/YemianBiaoti.vue'
import StatusTag from '../zujian/ZhuangtaiBiaoqian.vue'
import { http, errorMessage } from '../jiekou/Qingqiu'
import type { ClassGroup, Course, PageResult, Semester, Teacher, TeachingClass } from '../Leixing'
import {
  ASSESSMENT_LABELS,
  CATEGORY_LABELS,
  GRADE_STATUS,
  PERIOD_OPTIONS,
  WEEKDAY_NAMES,
  WEEKDAY_OPTIONS,
} from '../gongju/Changliang'
import { formatShortDate, scheduleText, weightText } from '../gongju/Geshihua'

const props = withDefaults(defineProps<{ reviewMode?: boolean }>(), { reviewMode: false })
const router = useRouter()

const loading = ref(false)
const bootstrapping = ref(true)
const semesters = ref<Semester[]>([])
const classes = ref<ClassGroup[]>([])
const courses = ref<Course[]>([])
const teachers = ref<Teacher[]>([])
const items = ref<TeachingClass[]>([])
const total = ref(0)

const filters = reactive({
  semesterId: undefined as number | undefined,
  gradeStatus: props.reviewMode ? 'SUBMITTED' : '',
  keyword: '',
})
const page = ref(1)
const size = ref(10)

const pageTitle = computed(() => (props.reviewMode ? '成绩审核' : '教学班管理'))
const pageSubtitle = computed(() => (props.reviewMode
  ? '审核教师提交的成绩，通过后即面向学生发布；退回或撤回须填写明确意见。'
  : '按学期维护开课计划、授课教师与排课安排，系统会自动为行政班在籍学生生成选课名单。'))

const statusOptions = computed(() => {
  if (props.reviewMode) {
    return [
      { value: 'SUBMITTED', label: '待审核' },
      { value: 'PUBLISHED', label: '已发布' },
      { value: 'DRAFT', label: '草稿（查看）' },
    ]
  }
  return Object.entries(GRADE_STATUS).map(([value, item]) => ({ value, label: item.label }))
})

onMounted(async () => {
  try {
    const [semesterList, classList, coursePage, teacherPage] = await Promise.all([
      http.get<Semester[]>('/semesters'),
      http.get<ClassGroup[]>('/classes'),
      http.get<PageResult<Course>>('/courses', { page: 1, size: 100 }),
      http.get<PageResult<Teacher>>('/teachers', { page: 1, size: 100 }),
    ])
    semesters.value = semesterList
    classes.value = classList
    courses.value = coursePage.items
    teachers.value = teacherPage.items
    const current = semesterList.find((semester) => semester.current)
    filters.semesterId = current?.id
    await loadList()
  } catch (error) {
    ElMessage.error(errorMessage(error))
  } finally {
    bootstrapping.value = false
  }
})

async function loadList() {
  loading.value = true
  try {
    const result = await http.get<PageResult<TeachingClass>>('/teaching-classes', {
      semesterId: filters.semesterId,
      gradeStatus: filters.gradeStatus,
      keyword: filters.keyword.trim(),
      page: page.value,
      size: size.value,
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
  loadList()
}

function resetFilters() {
  filters.semesterId = semesters.value.find((semester) => semester.current)?.id
  filters.gradeStatus = props.reviewMode ? 'SUBMITTED' : ''
  filters.keyword = ''
  page.value = 1
  loadList()
}

function handleSizeChange(value: number) {
  size.value = value
  page.value = 1
  loadList()
}

function openSheet(row: TeachingClass) {
  router.push(`/classes/${row.id}/grades`)
}

// ----------------------------- Create / edit dialog -----------------------------
interface TeachingForm {
  semesterId: number | undefined
  courseId: number | undefined
  teacherId: number | undefined
  classId: number | undefined
  capacity: number
  weekday: number
  startSection: number
  endSection: number
  weeks: string
  classroom: string
}

const dialogVisible = ref(false)
const dialogMode = ref<'create' | 'edit'>('create')
const editingId = ref<number | null>(null)
const saving = ref(false)
const form = reactive<TeachingForm>({
  semesterId: undefined,
  courseId: undefined,
  teacherId: undefined,
  classId: undefined,
  capacity: 45,
  weekday: 1,
  startSection: 1,
  endSection: 3,
  weeks: '1-16周',
  classroom: '',
})

const selectedCourse = computed(() => courses.value.find((course) => course.id === form.courseId))

function openCreate() {
  dialogMode.value = 'create'
  editingId.value = null
  Object.assign(form, {
    semesterId: filters.semesterId || semesters.value.find((semester) => semester.current)?.id,
    courseId: undefined,
    teacherId: undefined,
    classId: undefined,
    capacity: 45,
    weekday: 1,
    startSection: 1,
    endSection: 3,
    weeks: '1-16周',
    classroom: '',
  })
  dialogVisible.value = true
}

function openEdit(row: TeachingClass) {
  dialogMode.value = 'edit'
  editingId.value = row.id
  Object.assign(form, {
    semesterId: row.semesterId,
    courseId: row.courseId,
    teacherId: row.teacherId,
    classId: row.classId,
    capacity: row.capacity,
    weekday: row.weekday,
    startSection: row.startSection,
    endSection: row.endSection,
    weeks: row.weeks,
    classroom: row.classroom,
  })
  dialogVisible.value = true
}

async function submitForm() {
  if (!form.semesterId || !form.courseId || !form.teacherId || !form.classId) {
    ElMessage.warning('请完整选择学期、课程、授课教师和行政班')
    return
  }
  if (form.endSection < form.startSection) {
    ElMessage.warning('结束节次不能早于开始节次')
    return
  }
  if (!form.weeks.trim() || !form.classroom.trim()) {
    ElMessage.warning('请填写上课周次和上课地点')
    return
  }
  saving.value = true
  try {
    const payload = {
      ...form,
      weeks: form.weeks.trim(),
      classroom: form.classroom.trim(),
    }
    if (dialogMode.value === 'create') {
      await http.post<TeachingClass>('/teaching-classes', payload)
      ElMessage.success('教学班创建成功，已生成选课名单')
    } else {
      await http.put<TeachingClass>(`/teaching-classes/${editingId.value}`, payload)
      ElMessage.success('教学班安排已更新')
    }
    dialogVisible.value = false
    await loadList()
  } catch (error) {
    ElMessage.error(errorMessage(error))
  } finally {
    saving.value = false
  }
}

async function removeClass(row: TeachingClass) {
  try {
    await ElMessageBox.confirm(
      `确定删除「${row.courseName} · ${row.className}」吗？该教学班的空白选课名单将一并删除。`,
      '删除教学班',
      { confirmButtonText: '确认删除', cancelButtonText: '取消', type: 'warning' },
    )
    await http.del(`/teaching-classes/${row.id}`)
    ElMessage.success('教学班已删除')
    if (items.value.length === 1 && page.value > 1) page.value -= 1
    await loadList()
  } catch (error) {
    if (error !== 'cancel' && error !== 'close') ElMessage.error(errorMessage(error))
  }
}

function canEdit(row: TeachingClass): boolean {
  return !props.reviewMode && row.gradeStatus === 'DRAFT' && row.enteredCount === 0
}

function canDelete(row: TeachingClass): boolean {
  return canEdit(row)
}
</script>

<template>
  <div class="page">
    <PageHeader :title="pageTitle" :eyebrow="reviewMode ? 'QUALITY ASSURANCE' : 'COURSE OPERATIONS'" :subtitle="pageSubtitle">
      <template #actions>
        <el-button round :icon="Refresh" :loading="loading" @click="loadList">刷新</el-button>
        <el-button v-if="!reviewMode" type="primary" round :icon="Plus" @click="openCreate">新建教学班</el-button>
      </template>
    </PageHeader>

    <div v-if="reviewMode" class="review-banner">
      <span class="review-banner-icon"><el-icon><EditPen /></el-icon></span>
      <div>
        <strong>审核提示</strong>
        <p>审核通过即向学生发布成绩；若有误，请填写意见后退回。对于已发布教学班，可在详情页撤回重审。</p>
      </div>
      <span class="review-banner-count">{{ filters.gradeStatus === 'SUBMITTED' ? total : '—' }}<small> 个待审核</small></span>
    </div>

    <section class="filter-bar">
      <el-select v-model="filters.semesterId" placeholder="全部学期" clearable @change="applyFilters">
        <el-option
          v-for="semester in semesters"
          :key="semester.id"
          :label="`${semester.name}${semester.current ? ' · 当前' : ''}`"
          :value="semester.id"
        />
      </el-select>
      <el-select v-model="filters.gradeStatus" placeholder="全部状态" clearable @change="applyFilters">
        <el-option v-for="item in statusOptions" :key="item.value" :label="item.label" :value="item.value" />
      </el-select>
      <el-input
        v-model="filters.keyword"
        class="filter-keyword"
        placeholder="搜索课程、行政班、教师或教室"
        clearable
        :prefix-icon="Search"
        @keyup.enter="applyFilters"
        @clear="applyFilters"
      />
      <el-button type="primary" @click="applyFilters">查询</el-button>
      <el-button @click="resetFilters">重置</el-button>
      <span class="filter-spacer" />
      <span class="result-note">共 {{ total }} 个教学班</span>
    </section>

    <section class="table-card">
      <div class="table-wrap">
        <el-table v-loading="loading || bootstrapping" :data="items" min-height="280" style="width: 100%">
          <el-table-column label="课程" min-width="230">
            <template #default="{ row }">
              <div class="cell-main">{{ row.courseName }}</div>
              <div class="cell-sub">{{ row.courseCode }} · {{ CATEGORY_LABELS[row.courseCategory] || row.courseCategory }} · {{ row.credits }} 学分 · {{ ASSESSMENT_LABELS[row.assessmentType] || row.assessmentType }}</div>
            </template>
          </el-table-column>
          <el-table-column label="行政班" min-width="180">
            <template #default="{ row }">
              <div class="cell-main">{{ row.className }}</div>
              <div class="cell-sub">{{ row.majorName }} · {{ row.semesterName }}</div>
            </template>
          </el-table-column>
          <el-table-column label="授课教师" min-width="110">
            <template #default="{ row }">
              <div class="cell-main">{{ row.teacherName }}</div>
              <div class="cell-sub">{{ row.teacherNo }}</div>
            </template>
          </el-table-column>
          <el-table-column label="上课安排" min-width="185">
            <template #default="{ row }">
              <div class="cell-main schedule-cell">{{ scheduleText(row) }}</div>
              <div class="cell-sub">{{ row.weeks }} · 容量 {{ row.capacity }} 人</div>
            </template>
          </el-table-column>
          <el-table-column label="成绩状态" min-width="150">
            <template #default="{ row }">
              <StatusTag :status="row.gradeStatus" />
              <div class="cell-sub progress-sub">
                <span>已录入 {{ row.enteredCount }}/{{ row.enrolledCount }} 人</span>
                <div class="mini-track"><div class="mini-fill" :style="{ width: `${row.enrolledCount ? (row.enteredCount / row.enrolledCount) * 100 : 0}%` }" /></div>
              </div>
              <div v-if="row.gradeStatus === 'DRAFT' && row.reviewRemark" class="return-note">退回：{{ row.reviewRemark }}</div>
            </template>
          </el-table-column>
          <el-table-column label="操作" fixed="right" :width="reviewMode ? 116 : 180">
            <template #default="{ row }">
              <div class="row-actions">
                <el-button v-if="reviewMode" size="small" :type="row.gradeStatus === 'SUBMITTED' ? 'primary' : 'default'" round @click="openSheet(row)">
                  {{ row.gradeStatus === 'SUBMITTED' ? '审核' : '查看' }}
                </el-button>
                <template v-else>
                  <el-button link type="primary" @click="openSheet(row)">查看</el-button>
                  <el-button v-if="canEdit(row)" link type="primary" @click="openEdit(row)">调课</el-button>
                  <el-button v-if="canDelete(row)" link type="danger" @click="removeClass(row)">删除</el-button>
                </template>
              </div>
            </template>
          </el-table-column>
          <template #empty>
            <div class="empty-block">
              <el-icon><EditPen /></el-icon>
              <p>没有找到符合条件的教学班<br />请尝试调整筛选条件或新建一个教学班。</p>
            </div>
          </template>
        </el-table>
      </div>
      <div class="pager-row">
        <span>第 {{ page }} 页 · 每页 {{ size }} 条 · 共 {{ total }} 条</span>
        <el-pagination
          v-model:current-page="page"
          v-model:page-size="size"
          background
          layout="sizes, prev, pager, next"
          :page-sizes="[10, 20, 50]"
          :total="total"
          @current-change="loadList"
          @size-change="handleSizeChange"
        />
      </div>
    </section>

    <el-dialog v-model="dialogVisible" :title="dialogMode === 'create' ? '新建教学班' : '调整教学班安排'" width="700px" :close-on-click-modal="false">
      <div v-if="selectedCourse" class="form-hint">
        <strong>{{ selectedCourse.name }}</strong> 的成绩构成为 {{ weightText(selectedCourse) }}；总评将按此权重自动计算。
      </div>
      <div v-if="dialogMode === 'edit'" class="form-hint warn">
        仅可调整授课教师、容量与排课信息；已有成绩录入或非草稿状态的教学班不能调整。
      </div>
      <el-form label-position="top" @submit.prevent="submitForm">
        <div class="form-grid">
          <el-form-item label="学期" required>
            <el-select v-model="form.semesterId" placeholder="请选择学期" :disabled="dialogMode === 'edit'" style="width: 100%">
              <el-option v-for="semester in semesters" :key="semester.id" :label="semester.name" :value="semester.id" />
            </el-select>
          </el-form-item>
          <el-form-item label="课程" required>
            <el-select v-model="form.courseId" filterable placeholder="请选择课程" :disabled="dialogMode === 'edit'" style="width: 100%">
              <el-option
                v-for="course in courses"
                :key="course.id"
                :label="`${course.code} · ${course.name}（${course.credits} 学分）`"
                :value="course.id"
                :disabled="course.status !== 'ACTIVE'"
              />
            </el-select>
          </el-form-item>
          <el-form-item label="授课教师" required>
            <el-select v-model="form.teacherId" filterable placeholder="请选择教师" style="width: 100%">
              <el-option
                v-for="teacher in teachers"
                :key="teacher.id"
                :label="`${teacher.name} · ${teacher.title} · ${teacher.department}`"
                :value="teacher.id"
                :disabled="teacher.status !== 'ACTIVE'"
              />
            </el-select>
          </el-form-item>
          <el-form-item label="行政班" required>
            <el-select v-model="form.classId" filterable placeholder="请选择行政班" :disabled="dialogMode === 'edit'" style="width: 100%">
              <el-option
                v-for="item in classes"
                :key="item.id"
                :label="`${item.name}（${item.majorName}）`"
                :value="item.id"
              />
            </el-select>
          </el-form-item>
          <el-form-item label="教学班容量" required>
            <el-input-number v-model="form.capacity" :min="1" :max="300" controls-position="right" style="width: 100%" />
          </el-form-item>
          <el-form-item label="星期" required>
            <el-select v-model="form.weekday" style="width: 100%">
              <el-option v-for="item in WEEKDAY_OPTIONS" :key="item.value" :label="item.label" :value="item.value" />
            </el-select>
          </el-form-item>
          <el-form-item label="上课节次" required>
            <div class="period-pair">
              <el-select v-model="form.startSection" style="width: 100%">
                <el-option v-for="p in PERIOD_OPTIONS" :key="p" :label="`第 ${p} 节`" :value="p" />
              </el-select>
              <span>至</span>
              <el-select v-model="form.endSection" style="width: 100%">
                <el-option v-for="p in PERIOD_OPTIONS" :key="p" :label="`第 ${p} 节`" :value="p" :disabled="p < form.startSection" />
              </el-select>
            </div>
          </el-form-item>
          <el-form-item label="上课周次" required>
            <el-input v-model="form.weeks" maxlength="30" placeholder="例如：1-16周" />
          </el-form-item>
          <el-form-item label="上课地点" required class="span-2">
            <el-input v-model="form.classroom" maxlength="60" placeholder="例如：逸夫楼A101" />
          </el-form-item>
        </div>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="saving" @click="submitForm">
          {{ dialogMode === 'create' ? '创建教学班' : '保存调整' }}
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<style scoped>
.review-banner {
  display: flex;
  align-items: center;
  gap: 14px;
  margin-bottom: 17px;
  padding: 15px 18px;
  border: 1px solid #d8e7e2;
  border-radius: var(--radius);
  background: linear-gradient(100deg, #eff7f4, #f7fbf9);
}

.review-banner-icon {
  display: grid;
  width: 37px;
  height: 37px;
  flex: 0 0 37px;
  place-items: center;
  border-radius: 11px;
  color: #216654;
  background: #dceee8;
  font-size: 18px;
}

.review-banner div {
  flex: 1;
  min-width: 0;
}

.review-banner strong {
  color: var(--ink);
  font-size: 13px;
}

.review-banner p {
  margin: 3px 0 0;
  color: #5f7770;
  font-size: 12px;
  line-height: 1.6;
}

.review-banner-count {
  color: var(--ink);
  font-family: var(--font-serif);
  font-size: 26px;
  font-weight: 700;
  white-space: nowrap;
}

.review-banner-count small {
  color: var(--muted);
  font-family: var(--font-sans);
  font-size: 11px;
  font-weight: 400;
}

.result-note {
  color: var(--muted);
  font-size: 12px;
  white-space: nowrap;
}

.schedule-cell {
  font-size: 12px;
  font-weight: 500;
}

.progress-sub {
  display: flex;
  align-items: center;
  gap: 6px;
}

.mini-track {
  width: 44px;
  height: 4px;
  overflow: hidden;
  border-radius: 4px;
  background: #ede9df;
}

.mini-fill {
  height: 100%;
  border-radius: inherit;
  background: var(--jade);
}

.return-note {
  max-width: 170px;
  margin-top: 6px;
  overflow: hidden;
  color: #9b6a2d;
  font-size: 10px;
  line-height: 1.45;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.row-actions {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 2px;
}

.period-pair {
  display: flex;
  width: 100%;
  align-items: center;
  gap: 7px;
}

.period-pair span {
  color: var(--muted);
  font-size: 12px;
}

@media (max-width: 640px) {
  .review-banner {
    align-items: flex-start;
    flex-wrap: wrap;
  }

  .review-banner-count {
    padding-left: 51px;
  }
}
</style>
