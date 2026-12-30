<script setup lang="ts">
import { computed, onMounted, reactive, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  ArrowLeft,
  Check,
  CircleCheck,
  DocumentChecked,
  EditPen,
  InfoFilled,
  Lock,
  RefreshLeft,
  Upload,
  WarningFilled,
} from '@element-plus/icons-vue'
import PageHeader from '../zujian/YemianBiaoti.vue'
import StatusTag from '../zujian/ZhuangtaiBiaoqian.vue'
import { http, errorMessage } from '../jiekou/Qingqiu'
import { useAuthStore } from '../zhuangtai/DengluZhuangtai'
import type { GradeRow, GradeSheet } from '../Leixing'
import { CATEGORY_LABELS, gradeTone } from '../gongju/Changliang'
import { formatDateTime, scheduleText, scoreText, weightText } from '../gongju/Geshihua'

type ScoreField = 'usualScore' | 'midtermScore' | 'finalScore'
type FeedbackMode = 'RETURN' | 'REOPEN'

interface RowDraft {
  usualScore: string | number | null
  midtermScore: string | number | null
  finalScore: string | number | null
  remark: string
}

interface Preview {
  valid: boolean
  total: number | null
  letter: string | null
  point: number | null
}

const route = useRoute()
const router = useRouter()
const auth = useAuthStore()
const sheet = ref<GradeSheet | null>(null)
const drafts = reactive<Record<number, RowDraft>>({})
const loading = ref(true)
const saving = ref(false)
const submitting = ref(false)
const submittingId = ref<number | null>(null)
const reviewing = ref(false)
const dirty = ref(false)

const feedbackVisible = ref(false)
const feedbackMode = ref<FeedbackMode>('RETURN')
const feedbackRemark = ref('')
const feedbackLoading = ref(false)

const info = computed(() => sheet.value?.info)
const rows = computed<GradeRow[]>(() => sheet.value?.rows || [])
const editable = computed(() => auth.profile?.role === 'TEACHER' && info.value?.gradeStatus === 'DRAFT')
const isAcademic = computed(() => auth.profile?.role === 'ACADEMIC')
const editableRows = computed(() => (editable.value ? rows.value.filter((row) => !row.submittedAt) : []))
const submittedCount = computed(() => rows.value.filter((row) => Boolean(row.submittedAt)).length)

const weights = computed(() => ({
  u: info.value?.usualWeight || 0,
  m: info.value?.midtermWeight || 0,
  f: info.value?.finalWeight || 0,
}))

const previews = computed<Record<number, Preview>>(() => {
  const map: Record<number, Preview> = {}
  for (const row of rows.value) {
    map[row.id] = calculatePreview(row.id)
  }
  return map
})

const effectiveTotals = computed(() => rows.value
  .map((row) => (editable.value ? previews.value[row.id]?.total : row.totalScore))
  .filter((value): value is number => value !== null && value !== undefined))

const enteredCount = computed(() => effectiveTotals.value.length)
const progressPercent = computed(() => rows.value.length ? Math.round((enteredCount.value / rows.value.length) * 100) : 0)
const averageScore = computed(() => {
  if (!effectiveTotals.value.length) return null
  return effectiveTotals.value.reduce((sum, value) => sum + value, 0) / effectiveTotals.value.length
})
const highestScore = computed(() => effectiveTotals.value.length ? Math.max(...effectiveTotals.value) : null)
const passRate = computed(() => {
  if (!effectiveTotals.value.length) return null
  return (effectiveTotals.value.filter((value) => value >= 60).length / effectiveTotals.value.length) * 100
})
const invalidCount = computed(() => editableRows.value.filter((row) => !calculatePreview(row.id).valid).length)
const missingCount = computed(() => editableRows.value.filter((row) => calculatePreview(row.id).valid && calculatePreview(row.id).total === null).length)

const backLabel = computed(() => {
  if (auth.profile?.role === 'TEACHER') return '返回我的教学班'
  if (auth.profile?.role === 'ACADEMIC') return '返回成绩审核'
  return '返回教学班管理'
})

const flowNotice = computed(() => {
  const infoValue = info.value
  if (!infoValue) return ''
  if (infoValue.gradeStatus === 'DRAFT') {
    if (editable.value) return ''
    return '该教学班处于草稿状态，授课教师仍在录入成绩，暂不可审核。'
  }
  if (infoValue.gradeStatus === 'SUBMITTED') {
    if (isAcademic.value) return '授课教师已提交成绩。请核对录入完整性后通过审核，或填写意见退回修改。'
    return '成绩已提交教务处审核，审核期间不可修改。请耐心等待审核结果。'
  }
  return '成绩已审核发布，学生端成绩单可见。如需更正，请由教务人员撤回重审。'
})

const flowTone = computed(() => {
  if (info.value?.gradeStatus === 'PUBLISHED') return 'green'
  if (info.value?.gradeStatus === 'SUBMITTED') return 'blue'
  return 'amber'
})

const feedbackTitle = computed(() => (feedbackMode.value === 'RETURN' ? '退回成绩修改' : '撤回重审'))

onMounted(load)

async function load() {
  loading.value = true
  try {
    const data = await http.get<GradeSheet>(`/teaching-classes/${route.params.id}/sheet`)
    hydrate(data)
  } catch (error) {
    ElMessage.error(errorMessage(error))
  } finally {
    loading.value = false
  }
}

function hydrate(data: GradeSheet) {
  sheet.value = data
  for (const key of Object.keys(drafts)) delete drafts[Number(key)]
  for (const row of data.rows) {
    drafts[row.id] = {
      usualScore: row.usualScore,
      midtermScore: row.midtermScore,
      finalScore: row.finalScore,
      remark: row.remark || '',
    }
  }
  dirty.value = false
}

function toNumber(value: string | number | null | undefined): number | null {
  if (value === null || value === undefined || String(value).trim() === '') return null
  const n = Number(value)
  return Number.isFinite(n) ? n : null
}

function fieldInvalid(value: string | number | null | undefined): boolean {
  if (value === null || value === undefined || String(value).trim() === '') return false
  const n = Number(value)
  return !Number.isFinite(n) || n < 0 || n > 100
}

function letterFor(total: number): string {
  if (total >= 90) return '优秀'
  if (total >= 80) return '良好'
  if (total >= 70) return '中等'
  if (total >= 60) return '及格'
  return '不及格'
}

function pointFor(total: number): number {
  if (total >= 90) return 4
  if (total >= 80) return 3
  if (total >= 70) return 2
  if (total >= 60) return 1
  return 0
}

function calculatePreview(rowId: number): Preview {
  const draft = drafts[rowId]
  if (!draft) return { valid: true, total: null, letter: null, point: null }
  const { u, m, f } = weights.value
  const fields: Array<[string | number | null, number]> = [
    [draft.usualScore, u],
    [draft.midtermScore, m],
    [draft.finalScore, f],
  ]
  if (fields.some(([value, weight]) => weight > 0 && fieldInvalid(value))) {
    return { valid: false, total: null, letter: null, point: null }
  }
  if (fields.some(([value, weight]) => weight > 0 && toNumber(value) === null)) {
    return { valid: true, total: null, letter: null, point: null }
  }
  let weighted = 0
  for (const [value, weight] of fields) {
    weighted += (toNumber(value) || 0) * weight
  }
  const total = Math.round((weighted / 100) * 100) / 100
  const letter = letterFor(total)
  return { valid: true, total, letter, point: pointFor(total) }
}

function cellValue(row: GradeRow, field: ScoreField): string | number | null {
  return drafts[row.id]?.[field] ?? null
}

function rowEditable(row: GradeRow): boolean {
  return editable.value && !row.submittedAt
}

function rowCanSubmit(row: GradeRow): boolean {
  const preview = calculatePreview(row.id)
  return rowEditable(row) && preview.valid && preview.total !== null
}

function handleScoreInput(rowId: number, field: ScoreField, event: Event) {
  const draft = drafts[rowId]
  if (!draft) return
  const value = (event.target as HTMLInputElement).value
  draft[field] = value === '' ? null : value
  dirty.value = true
}

function handleRemarkInput(rowId: number, event: Event) {
  const draft = drafts[rowId]
  if (!draft) return
  draft.remark = (event.target as HTMLInputElement).value
  dirty.value = true
}

function totalOf(row: GradeRow): number | null {
  return rowEditable(row) ? calculatePreview(row.id).total : row.totalScore
}

function letterOf(row: GradeRow): string | null {
  return rowEditable(row) ? calculatePreview(row.id).letter : row.letterGrade
}

function pointOf(row: GradeRow): number | null {
  return rowEditable(row) ? calculatePreview(row.id).point : row.gradePoint
}

function scoreInputClass(row: GradeRow, field: ScoreField): string {
  const value = cellValue(row, field)
  if (fieldInvalid(value)) return 'invalid'
  const d = drafts[row.id]
  if (!d) return ''
  const changed = rowEditable(row) && toNumber(d[field]) !== toNumber(row[field])
  return changed ? 'changed' : ''
}

function undoLocal() {
  if (sheet.value) hydrate(sheet.value)
  ElMessage.info('已恢复到上次保存的内容')
}

async function saveDraft(silent = false): Promise<boolean> {
  if (!editable.value || !sheet.value) return false
  if (invalidCount.value > 0) {
    ElMessage.warning('有成绩超出 0–100 范围，请修正后再保存')
    return false
  }
  const entries = editableRows.value.map((row) => {
    const d = drafts[row.id]
    return {
      gradeId: row.id,
      usualScore: weights.value.u > 0 ? toNumber(d.usualScore) : null,
      midtermScore: weights.value.m > 0 ? toNumber(d.midtermScore) : null,
      finalScore: weights.value.f > 0 ? toNumber(d.finalScore) : null,
      remark: d.remark.trim() || null,
    }
  })
  if (!entries.length) return true
  saving.value = true
  try {
    const data = await http.put<GradeSheet>(`/teaching-classes/${route.params.id}/grades`, { entries })
    hydrate(data)
    if (!silent) ElMessage.success('成绩草稿已保存，总评成绩已按课程权重自动重算')
    return true
  } catch (error) {
    ElMessage.error(errorMessage(error))
    return false
  } finally {
    saving.value = false
  }
}

async function submitSheet() {
  if (!editable.value) return
  if (invalidCount.value > 0) {
    ElMessage.warning('存在不合法的成绩，请先修正')
    return
  }
  const readyCount = editableRows.value.filter((row) => calculatePreview(row.id).total !== null).length
  if (readyCount === 0) {
    ElMessage.warning('目前还没有填写完整的学生成绩，请先填写平时分、考试分等计权分项')
    return
  }
  try {
    await ElMessageBox.confirm(
      `将提交 ${readyCount} 名已填写完整的学生成绩；未填写完整的学生仍保留为草稿，可继续录入。全部学生提交后，教学班进入待审核。确认提交吗？`,
      '提交已填完的学生',
      { confirmButtonText: '确认提交', cancelButtonText: '再检查一下', type: 'warning' },
    )
  } catch {
    return
  }
  submitting.value = true
  try {
    if (dirty.value) {
      const saved = await saveDraft(true)
      if (!saved) return
    }
    const data = await http.post<GradeSheet>(`/teaching-classes/${route.params.id}/submit`)
    hydrate(data)
    ElMessage.success(data.info.gradeStatus === 'SUBMITTED'
      ? '全部学生成绩已提交，等待教务审核'
      : '已提交填写完整的学生成绩，其他学生可继续录入')
  } catch (error) {
    ElMessage.error(errorMessage(error))
  } finally {
    submitting.value = false
  }
}

async function submitStudent(row: GradeRow) {
  if (!rowEditable(row) || submittingId.value !== null) return
  if (invalidCount.value > 0) {
    ElMessage.warning('存在不合法的成绩，请先修正')
    return
  }
  const preview = calculatePreview(row.id)
  if (!preview.valid) {
    ElMessage.warning(`${row.studentName} 的成绩填写不合法，请修正后再提交`)
    return
  }
  if (preview.total === null) {
    ElMessage.warning(`请先填写完 ${row.studentName} 的平时分和考试分等计权分项后再提交`)
    return
  }
  try {
    await ElMessageBox.confirm(
      `确认提交 ${row.studentName}（${row.studentNo}）的成绩吗？提交后该学生成绩将锁定，其他学生仍可继续录入。`,
      '提交学生成绩',
      { confirmButtonText: '确认提交', cancelButtonText: '再检查一下', type: 'warning' },
    )
  } catch {
    return
  }
  submittingId.value = row.id
  try {
    if (dirty.value) {
      const saved = await saveDraft(true)
      if (!saved) return
    }
    const data = await http.post<GradeSheet>(`/teaching-classes/${route.params.id}/grades/${row.id}/submit`)
    hydrate(data)
    ElMessage.success(data.info.gradeStatus === 'SUBMITTED'
      ? `${row.studentName} 的成绩已提交，且全部学生均已提交，等待教务审核`
      : `${row.studentName} 的成绩已提交，其他学生可继续录入`)
  } catch (error) {
    ElMessage.error(errorMessage(error))
  } finally {
    submittingId.value = null
  }
}

async function approve() {
  if (!sheet.value) return
  try {
    await ElMessageBox.confirm(
      `确认通过「${sheet.value.info.courseName} · ${sheet.value.info.className}」的成绩审核并发布吗？发布后学生即可查询；如需更正，只能撤回重审。`,
      '审核通过并发布',
      { confirmButtonText: '通过并发布', cancelButtonText: '取消', type: 'success' },
    )
  } catch {
    return
  }
  reviewing.value = true
  try {
    const data = await http.post<GradeSheet>(`/teaching-classes/${route.params.id}/review`, {
      decision: 'APPROVE',
      remark: '',
    })
    hydrate(data)
    ElMessage.success('审核通过，成绩已向学生发布')
  } catch (error) {
    ElMessage.error(errorMessage(error))
  } finally {
    reviewing.value = false
  }
}

function openFeedback(mode: FeedbackMode) {
  feedbackMode.value = mode
  feedbackRemark.value = ''
  feedbackVisible.value = true
}

async function submitFeedback() {
  const remark = feedbackRemark.value.trim()
  if (!remark) {
    ElMessage.warning(feedbackMode.value === 'RETURN' ? '请填写退回意见，便于教师修改' : '请填写撤回重审的原因')
    return
  }
  feedbackLoading.value = true
  try {
    const data = feedbackMode.value === 'RETURN'
      ? await http.post<GradeSheet>(`/teaching-classes/${route.params.id}/review`, { decision: 'RETURN', remark })
      : await http.post<GradeSheet>(`/teaching-classes/${route.params.id}/reopen`, { remark })
    hydrate(data)
    feedbackVisible.value = false
    ElMessage.success(feedbackMode.value === 'RETURN' ? '成绩已退回授课教师修改' : '已撤回重审，学生端暂停展示该教学班成绩')
  } catch (error) {
    ElMessage.error(errorMessage(error))
  } finally {
    feedbackLoading.value = false
  }
}

function goBack() {
  const role = auth.profile?.role
  if (role === 'TEACHER') router.push('/my-classes')
  else if (role === 'ACADEMIC') router.push('/review')
  else router.push('/offerings')
}
</script>

<template>
  <div class="page grade-sheet-page">
    <PageHeader
      eyebrow="GRADE WORKBENCH"
      :title="info?.courseName || '成绩明细'"
      :subtitle="info ? `${info.className} · ${info.teacherName}老师 · ${info.semesterName}` : '正在加载教学班信息…'"
    >
      <template #actions>
        <el-button round :icon="ArrowLeft" @click="goBack">{{ backLabel }}</el-button>
        <template v-if="editable">
          <el-button round :icon="RefreshLeft" :disabled="!dirty || saving" @click="undoLocal">撤销修改</el-button>
          <el-button round :icon="Upload" :loading="saving" @click="saveDraft(false)">保存草稿</el-button>
          <el-button type="primary" round :icon="DocumentChecked" :loading="submitting" @click="submitSheet">提交已填完学生</el-button>
        </template>
        <template v-if="isAcademic && info?.gradeStatus === 'SUBMITTED'">
          <el-button round type="danger" plain @click="openFeedback('RETURN')">退回修改</el-button>
          <el-button type="primary" round :icon="CircleCheck" :loading="reviewing" @click="approve">审核通过并发布</el-button>
        </template>
        <el-button v-if="isAcademic && info?.gradeStatus === 'PUBLISHED'" round type="warning" plain @click="openFeedback('REOPEN')">撤回重审</el-button>
      </template>
    </PageHeader>

    <div v-if="loading && !sheet" class="card card-pad">
      <el-skeleton :rows="9" animated />
    </div>

    <template v-else-if="sheet && info">
      <section class="sheet-overview">
        <div class="sheet-title-card card">
          <div class="sheet-tags">
            <StatusTag :status="info.gradeStatus" />
            <span class="pill-soft">{{ CATEGORY_LABELS[info.courseCategory] || info.courseCategory }}</span>
            <span class="pill-soft">{{ info.assessmentType === 'CHECK' ? '考查' : '考试' }}</span>
            <span class="pill-soft">{{ info.credits }} 学分</span>
          </div>
          <h2>{{ info.courseName }}</h2>
          <p class="sheet-title-sub">{{ info.courseCode }} · {{ info.className }} · {{ info.majorName }}</p>
          <div class="sheet-meta-grid">
            <div>
              <span>授课教师</span>
              <strong>{{ info.teacherName }} <small>{{ info.teacherNo }}</small></strong>
            </div>
            <div>
              <span>上课安排</span>
              <strong>{{ scheduleText(info) }}</strong>
            </div>
            <div>
              <span>成绩构成</span>
              <strong>{{ weightText(info) }}</strong>
            </div>
            <div>
              <span>教学班代码</span>
              <strong class="mono">{{ info.code }}</strong>
            </div>
          </div>
        </div>

        <div class="sheet-stat-card card">
          <div class="sheet-stat-top">
            <span>成绩录入进度</span>
            <span class="sheet-stat-badge" :class="{ done: enteredCount === rows.length && rows.length > 0 }">{{ progressPercent }}%</span>
          </div>
          <div class="sheet-stat-number">
            <strong>{{ enteredCount }}</strong><span>/ {{ rows.length }} 人</span>
          </div>
          <div class="stat-progress"><div class="stat-progress-fill" :style="{ width: `${progressPercent}%` }" /></div>
          <div class="sheet-stat-grid">
            <div><span>平均分</span><b>{{ scoreText(averageScore) }}</b></div>
            <div><span>最高分</span><b>{{ scoreText(highestScore) }}</b></div>
            <div><span>及格率</span><b>{{ passRate === null ? '—' : `${passRate.toFixed(1)}%` }}</b></div>
          </div>
        </div>
      </section>

      <div v-if="info.reviewRemark" class="feedback-banner" :class="{ reopened: info.gradeStatus === 'DRAFT' && info.publishedAt === null }">
        <span class="feedback-icon"><el-icon><WarningFilled /></el-icon></span>
        <div>
          <strong>{{ info.gradeStatus === 'DRAFT' ? '教务退回 / 撤回意见' : '审核意见' }}</strong>
          <p>{{ info.reviewRemark }}</p>
        </div>
      </div>

      <div v-if="editable" class="entry-tip">
        <span class="entry-tip-icon"><el-icon><EditPen /></el-icon></span>
        <div>
          <strong>录入提示</strong>
          <p>按课程权重自动计算总评：{{ weightText(info) }}。未设置权重的分项无需填写。每位学生填写完整平时分、考试分等全部计权分项后即可单独提交，不必等其他学生；全部学生提交后，教学班进入待审核。</p>
        </div>
        <span v-if="dirty" class="unsaved-mark">有未保存修改</span>
        <span v-else class="saved-mark"><el-icon><Check /></el-icon>已保存</span>
      </div>
      <div v-else class="flow-banner" :class="`flow-${flowTone}`">
        <el-icon>
          <Lock v-if="info.gradeStatus !== 'PUBLISHED'" />
          <CircleCheck v-else />
        </el-icon>
        <span>{{ flowNotice }}</span>
      </div>

      <section class="card sheet-table-card">
        <div class="sheet-table-head">
          <div>
            <h3>成绩明细表</h3>
            <p>{{ editable ? '每位学生填写完整计权分项后，可在该行点“提交”；提交后该学生成绩锁定，其他学生仍可继续录入。' : '成绩明细由授课教师录入，按学号顺序展示。' }}</p>
          </div>
          <div class="table-legend">
            <span v-if="editable" class="legend-chip legend-gray">已提交 {{ submittedCount }} / {{ rows.length }} 人</span>
            <span v-if="editable && missingCount > 0" class="legend-chip legend-amber">{{ missingCount }} 人未录完</span>
            <span v-if="editable && invalidCount > 0" class="legend-chip legend-red">{{ invalidCount }} 条超出范围</span>
            <span class="legend-chip legend-gray">满分 100 · 及格 60</span>
          </div>
        </div>
        <div class="table-wrap">
          <el-table :data="rows" class="grade-table" style="width: 100%">
            <el-table-column type="index" label="#" width="50" align="center" />
            <el-table-column label="学生" min-width="158" fixed="left">
              <template #default="{ row }">
                <div class="student-cell">
                  <span class="student-avatar">{{ row.studentName.slice(0, 1) }}</span>
                  <div>
                    <div class="cell-main">{{ row.studentName }}</div>
                    <div class="cell-sub mono">{{ row.studentNo }}</div>
                  </div>
                </div>
              </template>
            </el-table-column>
            <el-table-column v-if="weights.u > 0" :label="`平时 · ${weights.u}%`" min-width="112">
              <template #default="{ row }">
                <input
                  v-if="rowEditable(row)"
                  class="score-input"
                  :class="scoreInputClass(row, 'usualScore')"
                  type="number"
                  min="0"
                  max="100"
                  step="0.1"
                  placeholder="—"
                  :value="cellValue(row, 'usualScore') ?? ''"
                  @input="handleScoreInput(row.id, 'usualScore', $event)"
                />
                <span v-else class="score-print">{{ scoreText(row.usualScore) }}</span>
              </template>
            </el-table-column>
            <el-table-column v-if="weights.m > 0" :label="`期中 · ${weights.m}%`" min-width="112">
              <template #default="{ row }">
                <input
                  v-if="rowEditable(row)"
                  class="score-input"
                  :class="scoreInputClass(row, 'midtermScore')"
                  type="number"
                  min="0"
                  max="100"
                  step="0.1"
                  placeholder="—"
                  :value="cellValue(row, 'midtermScore') ?? ''"
                  @input="handleScoreInput(row.id, 'midtermScore', $event)"
                />
                <span v-else class="score-print">{{ scoreText(row.midtermScore) }}</span>
              </template>
            </el-table-column>
            <el-table-column v-if="weights.f > 0" :label="`期末 · ${weights.f}%`" min-width="112">
              <template #default="{ row }">
                <input
                  v-if="rowEditable(row)"
                  class="score-input"
                  :class="scoreInputClass(row, 'finalScore')"
                  type="number"
                  min="0"
                  max="100"
                  step="0.1"
                  placeholder="—"
                  :value="cellValue(row, 'finalScore') ?? ''"
                  @input="handleScoreInput(row.id, 'finalScore', $event)"
                />
                <span v-else class="score-print">{{ scoreText(row.finalScore) }}</span>
              </template>
            </el-table-column>
            <el-table-column label="总评" min-width="92" align="center">
              <template #default="{ row }">
                <span class="total-score" :class="`ts-${gradeTone(totalOf(row))}`">{{ totalOf(row) === null ? '—' : Number(totalOf(row)).toFixed(1) }}</span>
              </template>
            </el-table-column>
            <el-table-column label="绩点 / 等级" min-width="122">
              <template #default="{ row }">
                <template v-if="totalOf(row) !== null">
                  <div class="cell-main">{{ pointOf(row)?.toFixed(2) }} <small>绩点</small></div>
                  <div class="cell-sub">{{ letterOf(row) || '—' }}</div>
                </template>
                <span v-else class="muted">待录入完整</span>
              </template>
            </el-table-column>
            <el-table-column label="提交状态" width="118" align="center">
              <template #default="{ row }">
                <span
                  v-if="row.submittedAt"
                  class="row-submitted"
                  :title="`提交时间：${formatDateTime(row.submittedAt)}`"
                >
                  <el-icon><CircleCheck /></el-icon>已提交
                </span>
                <el-button
                  v-else-if="editable"
                  size="small"
                  type="primary"
                  plain
                  :loading="submittingId === row.id"
                  :disabled="submittingId !== null || saving || !rowCanSubmit(row)"
                  :title="rowCanSubmit(row) ? '' : '请先填写完整平时分和考试分等计权分项'"
                  @click="submitStudent(row)"
                >
                  提交
                </el-button>
                <span v-else class="row-unsubmitted">未提交</span>
              </template>
            </el-table-column>
            <el-table-column label="备注" min-width="170">
              <template #default="{ row }">
                <input
                  v-if="rowEditable(row)"
                  class="remark-input"
                  type="text"
                  maxlength="200"
                  placeholder="缺考、缓考等备注（选填）"
                  :value="drafts[row.id]?.remark ?? ''"
                  @input="handleRemarkInput(row.id, $event)"
                />
                <span v-else class="remark-text">{{ row.remark || '—' }}</span>
              </template>
            </el-table-column>
            <el-table-column label="最后更新" min-width="132">
              <template #default="{ row }">
                <span class="updated-at">{{ formatDateTime(row.updatedAt) }}</span>
              </template>
            </el-table-column>
            <template #empty>
              <div class="empty-block"><el-icon><InfoFilled /></el-icon><p>该教学班暂无学生名单</p></div>
            </template>
          </el-table>
        </div>
        <div class="sheet-table-foot">
          <span><el-icon><InfoFilled /></el-icon> 总评 = 平时 × {{ weights.u }}% + 期中 × {{ weights.m }}% + 期末 × {{ weights.f }}%（保留两位小数）</span>
          <span v-if="info.submittedAt">提交时间：{{ formatDateTime(info.submittedAt) }}</span>
          <span v-if="info.publishedAt">发布时间：{{ formatDateTime(info.publishedAt) }}</span>
        </div>
      </section>
    </template>

    <el-dialog v-model="feedbackVisible" :title="feedbackTitle" width="520px" :close-on-click-modal="false">
      <div class="form-hint" :class="{ warn: feedbackMode === 'RETURN' }">
        <template v-if="feedbackMode === 'RETURN'">
          退回后教学班恢复为草稿状态，成绩保留但教师可继续修改，修改完成后需重新提交审核。请写明需要修正的具体问题。
        </template>
        <template v-else>
          撤回后教学班成绩将恢复为草稿状态，并暂停向学生展示；教师修改并重新提交、审核通过后会再次发布。
        </template>
      </div>
      <el-form label-position="top">
        <el-form-item :label="feedbackMode === 'RETURN' ? '退回意见' : '撤回原因'" required>
          <el-input
            v-model="feedbackRemark"
            type="textarea"
            :rows="4"
            maxlength="300"
            show-word-limit
            :placeholder="feedbackMode === 'RETURN' ? '例如：请核对期末成绩与原始试卷后重新提交。' : '例如：发现 2 名学生平时成绩录入有误，需更正后重新发布。'"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="feedbackVisible = false">取消</el-button>
        <el-button :type="feedbackMode === 'RETURN' ? 'danger' : 'warning'" :loading="feedbackLoading" @click="submitFeedback">
          {{ feedbackMode === 'RETURN' ? '确认退回' : '确认撤回重审' }}
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<style scoped>
.sheet-overview {
  display: grid;
  grid-template-columns: minmax(0, 1.55fr) minmax(260px, 0.72fr);
  gap: 17px;
  margin-bottom: 16px;
}

.sheet-title-card {
  padding: 23px 25px 21px;
  background:
    radial-gradient(circle at 95% 5%, rgba(203, 168, 103, 0.12), transparent 15rem),
    #fff;
}

.sheet-tags {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 7px;
}

.sheet-title-card h2 {
  margin: 15px 0 4px;
  color: var(--ink);
  font-family: var(--font-serif);
  font-size: 27px;
  font-weight: 700;
  line-height: 1.35;
}

.sheet-title-sub {
  margin: 0 0 18px;
  color: var(--muted);
  font-size: 12px;
}

.sheet-meta-grid {
  display: grid;
  grid-template-columns: 1.1fr 1.5fr 1.6fr 1.2fr;
  gap: 12px;
  padding-top: 15px;
  border-top: 1px solid #f0ece3;
}

.sheet-meta-grid span,
.sheet-stat-grid span {
  display: block;
  margin-bottom: 4px;
  color: var(--muted);
  font-size: 10px;
  letter-spacing: 0.03em;
}

.sheet-meta-grid strong {
  display: block;
  color: var(--text-2);
  font-size: 12px;
  font-weight: 500;
  line-height: 1.55;
}

.sheet-meta-grid small {
  color: var(--muted);
  font-size: 10px;
  font-weight: 400;
}

.sheet-stat-card {
  display: flex;
  flex-direction: column;
  padding: 22px 23px 19px;
  color: #fff;
  border: none;
  background:
    radial-gradient(circle at 105% -10%, rgba(229, 191, 128, 0.22), transparent 13rem),
    linear-gradient(145deg, #1b4439, #1d5d4f);
  box-shadow: 0 14px 30px rgba(24, 73, 61, 0.15);
}

.sheet-stat-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  color: rgba(255, 255, 255, 0.64);
  font-size: 12px;
}

.sheet-stat-badge {
  padding: 3px 8px;
  border-radius: 99px;
  color: #e6c68a;
  background: rgba(255, 255, 255, 0.09);
  font-size: 11px;
  font-weight: 600;
}

.sheet-stat-badge.done {
  color: #b9eddc;
}

.sheet-stat-number {
  display: flex;
  align-items: baseline;
  gap: 7px;
  margin: 10px 0 12px;
}

.sheet-stat-number strong {
  font-family: var(--font-serif);
  font-size: 42px;
  font-weight: 700;
  line-height: 1;
}

.sheet-stat-number span {
  color: rgba(255, 255, 255, 0.58);
  font-size: 13px;
}

.stat-progress {
  height: 7px;
  overflow: hidden;
  margin-bottom: 18px;
  border-radius: 8px;
  background: rgba(255, 255, 255, 0.13);
}

.stat-progress-fill {
  height: 100%;
  border-radius: inherit;
  background: #e3bf7d;
  transition: width 0.4s ease;
}

.sheet-stat-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 10px;
  margin-top: auto;
}

.sheet-stat-grid > div {
  padding-top: 10px;
  border-top: 1px solid rgba(255, 255, 255, 0.12);
}

.sheet-stat-grid span {
  color: rgba(255, 255, 255, 0.5);
}

.sheet-stat-grid b {
  font-family: var(--font-serif);
  font-size: 19px;
  font-weight: 600;
}

.feedback-banner {
  display: flex;
  align-items: flex-start;
  gap: 11px;
  margin-bottom: 15px;
  padding: 13px 16px;
  border: 1px solid #f0dbbc;
  border-radius: var(--radius);
  color: #775326;
  background: #fdf5e9;
}

.feedback-banner.reopened {
  border-color: #ecd4cd;
  color: #86473e;
  background: #fdf0ed;
}

.feedback-icon {
  margin-top: 1px;
  font-size: 18px;
}

.feedback-banner strong {
  font-size: 12px;
  font-weight: 600;
}

.feedback-banner p {
  margin: 3px 0 0;
  font-size: 12px;
  line-height: 1.65;
  white-space: pre-wrap;
}

.entry-tip,
.flow-banner {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 15px;
  padding: 13px 17px;
  border: 1px solid #d7e5e0;
  border-radius: var(--radius);
  color: #3c5c53;
  background: #f0f6f4;
}

.entry-tip-icon {
  display: grid;
  width: 31px;
  height: 31px;
  flex: 0 0 31px;
  place-items: center;
  border-radius: 9px;
  color: #236856;
  background: #dbede7;
  font-size: 15px;
}

.entry-tip div {
  flex: 1;
  min-width: 0;
}

.entry-tip strong {
  font-size: 12px;
  font-weight: 600;
}

.entry-tip p {
  margin: 2px 0 0;
  color: #647b73;
  font-size: 11px;
  line-height: 1.55;
}

.unsaved-mark,
.saved-mark {
  flex: 0 0 auto;
  padding: 5px 9px;
  border-radius: 99px;
  font-size: 11px;
  white-space: nowrap;
}

.unsaved-mark {
  color: #966220;
  background: #fbf0dd;
}

.saved-mark {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  color: #2b725f;
  background: #e1f1eb;
}

.flow-banner {
  font-size: 12px;
  line-height: 1.65;
}

.flow-banner .el-icon {
  flex: 0 0 auto;
  font-size: 18px;
}

.flow-green {
  border-color: #d6e8e1;
  color: #2c6c59;
  background: #eef7f4;
}

.flow-blue {
  border-color: #d8e4ee;
  color: #3e6589;
  background: #f0f5fa;
}

.flow-amber {
  border-color: #f0e2c9;
  color: #80602e;
  background: #fcf6eb;
}

.sheet-table-card {
  overflow: hidden;
}

.sheet-table-head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 14px;
  padding: 20px 22px 16px;
}

.sheet-table-head h3 {
  margin: 0;
  color: var(--ink);
  font-family: var(--font-serif);
  font-size: 19px;
  font-weight: 700;
}

.sheet-table-head p {
  margin: 5px 0 0;
  color: var(--muted);
  font-size: 11px;
  line-height: 1.6;
}

.table-legend {
  display: flex;
  flex-wrap: wrap;
  justify-content: flex-end;
  gap: 6px;
}

.legend-chip {
  padding: 4px 9px;
  border-radius: 99px;
  font-size: 10px;
  white-space: nowrap;
}

.legend-amber { color: #8f641f; background: #fbf1df; }
.legend-red { color: #9b453a; background: #fae9e5; }
.legend-gray { color: #6e7c76; background: #f1efea; }

.grade-table :deep(td.el-table__cell) {
  padding: 8px 0;
}

.student-cell {
  display: flex;
  align-items: center;
  gap: 9px;
}

.student-avatar {
  display: grid;
  width: 30px;
  height: 30px;
  flex: 0 0 30px;
  place-items: center;
  border-radius: 9px;
  color: #2b6f5d;
  background: #e8f2ee;
  font-family: var(--font-serif);
  font-size: 14px;
}

.score-input,
.remark-input {
  height: 34px;
  border: 1px solid #e0dbd0;
  border-radius: 8px;
  outline: none;
  color: var(--text);
  background: #fff;
  font-size: 13px;
  transition: 0.16s ease;
}

.score-input {
  width: 78px;
  padding: 0 8px;
  text-align: center;
  font-weight: 600;
}

.score-input:focus,
.remark-input:focus {
  border-color: var(--jade);
  box-shadow: 0 0 0 3px rgba(30, 106, 88, 0.09);
}

.score-input.changed {
  border-color: #c7a05a;
  background: #fffaf0;
}

.score-input.invalid {
  border-color: #c85649;
  color: #a54137;
  background: #fdf0ed;
}

.remark-input {
  width: 150px;
  padding: 0 9px;
  font-size: 12px;
}

.score-print {
  color: var(--text);
  font-size: 14px;
  font-weight: 600;
}

.total-score {
  display: inline-grid;
  min-width: 53px;
  height: 34px;
  place-items: center;
  border-radius: 9px;
  font-family: var(--font-serif);
  font-size: 18px;
  font-weight: 700;
}

.ts-green { color: #1f6754; background: #e4f1ec; }
.ts-teal { color: #287173; background: #e6f2f2; }
.ts-blue { color: #3d6590; background: #eaf1f8; }
.ts-amber { color: #97641f; background: #fbf1df; }
.ts-red { color: #a6443a; background: #fbeae6; }
.ts-gray { color: #8b9490; background: #f1efea; }

.remark-text,
.updated-at {
  color: var(--muted);
  font-size: 11px;
  line-height: 1.55;
}

.sheet-table-foot {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 8px 20px;
  padding: 13px 22px;
  border-top: 1px solid var(--line);
  color: var(--muted);
  background: #fbfaf6;
  font-size: 11px;
  line-height: 1.55;
}

.sheet-table-foot span {
  display: inline-flex;
  align-items: center;
  gap: 5px;
}

.row-submitted {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  color: #2c7a5b;
  font-size: 12px;
  font-weight: 500;
  white-space: nowrap;
}

.row-unsubmitted {
  color: var(--muted);
  font-size: 12px;
}

@media (max-width: 1100px) {
  .sheet-overview {
    grid-template-columns: 1fr;
  }

  .sheet-stat-card {
    min-height: 188px;
  }

  .sheet-meta-grid {
    grid-template-columns: 1fr 1fr;
  }
}

@media (max-width: 640px) {
  .sheet-title-card,
  .sheet-stat-card {
    padding: 18px;
  }

  .sheet-meta-grid {
    grid-template-columns: 1fr;
    gap: 10px;
  }

  .entry-tip,
  .flow-banner {
    align-items: flex-start;
    flex-wrap: wrap;
  }

  .entry-tip .unsaved-mark,
  .entry-tip .saved-mark {
    margin-left: 43px;
  }

  .sheet-table-head {
    flex-direction: column;
    padding: 17px 15px 13px;
  }

  .table-legend {
    justify-content: flex-start;
  }

  .sheet-table-foot {
    padding: 12px 15px;
  }
}
</style>
