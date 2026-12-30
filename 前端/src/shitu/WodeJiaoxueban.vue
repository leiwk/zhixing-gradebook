<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { ArrowRight, Checked, EditPen, Refresh, Search, Timer } from '@element-plus/icons-vue'
import PageHeader from '../zujian/YemianBiaoti.vue'
import StatusTag from '../zujian/ZhuangtaiBiaoqian.vue'
import { http, errorMessage } from '../jiekou/Qingqiu'
import type { PageResult, Semester, TeachingClass } from '../Leixing'
import { CATEGORY_LABELS } from '../gongju/Changliang'
import { scheduleText } from '../gongju/Geshihua'

const router = useRouter()
const loading = ref(false)
const semesters = ref<Semester[]>([])
const selectedSemesterId = ref<number | undefined>(undefined)
const allItems = ref<TeachingClass[]>([])
const statusFilter = ref('')
const keyword = ref('')

const filtered = computed(() => {
  const kw = keyword.value.trim().toLowerCase()
  return allItems.value.filter((item) => {
    const matchesStatus = !statusFilter.value || item.gradeStatus === statusFilter.value
    const matchesKeyword = !kw || item.courseName.toLowerCase().includes(kw)
      || item.courseCode.toLowerCase().includes(kw)
      || item.className.toLowerCase().includes(kw)
    return matchesStatus && matchesKeyword
  })
})

const counts = computed(() => ({
  DRAFT: allItems.value.filter((item) => item.gradeStatus === 'DRAFT').length,
  SUBMITTED: allItems.value.filter((item) => item.gradeStatus === 'SUBMITTED').length,
  PUBLISHED: allItems.value.filter((item) => item.gradeStatus === 'PUBLISHED').length,
}))

onMounted(async () => {
  try {
    semesters.value = await http.get<Semester[]>('/semesters')
    selectedSemesterId.value = semesters.value.find((semester) => semester.current)?.id
    await load()
  } catch (error) {
    ElMessage.error(errorMessage(error))
  }
})

async function load() {
  loading.value = true
  try {
    const result = await http.get<PageResult<TeachingClass>>('/teaching-classes', {
      semesterId: selectedSemesterId.value,
      page: 1,
      size: 100,
    })
    allItems.value = result.items
  } catch (error) {
    ElMessage.error(errorMessage(error))
  } finally {
    loading.value = false
  }
}

function goSheet(tc: TeachingClass) {
  router.push(`/classes/${tc.id}/grades`)
}

function cardAction(tc: TeachingClass): string {
  if (tc.gradeStatus === 'DRAFT') return tc.enteredCount === 0 ? '开始录入' : (tc.enteredCount < tc.enrolledCount ? '继续录入' : '核对并提交')
  if (tc.gradeStatus === 'SUBMITTED') return '查看审核进度'
  return '查看已发布成绩'
}
</script>

<template>
  <div class="page">
    <PageHeader
      eyebrow="MY TEACHING CLASSES"
      title="我的教学班"
      subtitle="仅展示本人任教的教学班。草稿状态可录入并提交成绩；提交后进入教务处审核，审核通过即发布。"
    >
      <template #actions>
        <el-button round :icon="Refresh" :loading="loading" @click="load">刷新</el-button>
        <el-button round type="primary" @click="router.push('/analytics')">查看成绩分析</el-button>
      </template>
    </PageHeader>

    <section class="filter-bar">
      <el-select v-model="selectedSemesterId" placeholder="全部学期" clearable @change="load">
        <el-option v-for="semester in semesters" :key="semester.id" :label="`${semester.name}${semester.current ? ' · 当前' : ''}`" :value="semester.id" />
      </el-select>
      <div class="status-tabs">
        <button type="button" :class="{ active: statusFilter === '' }" @click="statusFilter = ''">全部 <b>{{ allItems.length }}</b></button>
        <button type="button" :class="{ active: statusFilter === 'DRAFT' }" @click="statusFilter = 'DRAFT'">草稿 <b>{{ counts.DRAFT }}</b></button>
        <button type="button" :class="{ active: statusFilter === 'SUBMITTED' }" @click="statusFilter = 'SUBMITTED'">待审核 <b>{{ counts.SUBMITTED }}</b></button>
        <button type="button" :class="{ active: statusFilter === 'PUBLISHED' }" @click="statusFilter = 'PUBLISHED'">已发布 <b>{{ counts.PUBLISHED }}</b></button>
      </div>
      <el-input v-model="keyword" class="filter-keyword" placeholder="搜索课程或行政班" clearable :prefix-icon="Search" />
      <span class="filter-spacer" />
      <span class="result-note">当前显示 {{ filtered.length }} 个教学班</span>
    </section>

    <div v-loading="loading" class="class-grid-wrap">
      <div v-if="filtered.length" class="class-grid">
        <article v-for="tc in filtered" :key="tc.id" class="class-card card">
          <div class="cc-ribbon" :class="`ribbon-${tc.gradeStatus.toLowerCase()}`" />
          <div class="cc-head">
            <div>
              <StatusTag :status="tc.gradeStatus" />
              <span class="pill-soft category-pill">{{ CATEGORY_LABELS[tc.courseCategory] || tc.courseCategory }}</span>
            </div>
            <span class="cc-code mono">{{ tc.code }}</span>
          </div>
          <h3>{{ tc.courseName }}</h3>
          <p class="cc-class">{{ tc.className }} <span>· {{ tc.majorName }}</span></p>
          <div class="cc-info-grid">
            <div>
              <span>上课时间</span>
              <strong>{{ scheduleText(tc) }}</strong>
            </div>
            <div>
              <span>教学周期</span>
              <strong>{{ tc.weeks }} · {{ tc.classroom }}</strong>
            </div>
            <div>
              <span>学分 / 考核</span>
              <strong>{{ tc.credits }} 学分 · {{ tc.assessmentType === 'CHECK' ? '考查' : '考试' }}</strong>
            </div>
            <div>
              <span>成绩构成</span>
              <strong>平时 {{ tc.usualWeight }}% · 期中 {{ tc.midtermWeight }}% · 期末 {{ tc.finalWeight }}%</strong>
            </div>
          </div>
          <div class="cc-progress">
            <div class="progress-copy">
              <span>已录入 {{ tc.enteredCount }} / {{ tc.enrolledCount }} 人</span>
              <b>{{ tc.enrolledCount ? Math.round((tc.enteredCount / tc.enrolledCount) * 100) : 0 }}%</b>
            </div>
            <div class="progress-track">
              <div class="progress-fill" :class="`fill-${tc.gradeStatus.toLowerCase()}`" :style="{ width: `${tc.enrolledCount ? (tc.enteredCount / tc.enrolledCount) * 100 : 0}%` }" />
            </div>
          </div>
          <div v-if="tc.reviewRemark && tc.gradeStatus === 'DRAFT'" class="cc-remark">
            <strong>教务退回意见</strong>
            <span>{{ tc.reviewRemark }}</span>
          </div>
          <div v-if="tc.gradeStatus === 'SUBMITTED'" class="cc-tip tip-blue">
            <el-icon><Timer /></el-icon>已提交，等待教务处审核。审核期间不能修改。
          </div>
          <div v-else-if="tc.gradeStatus === 'PUBLISHED'" class="cc-tip tip-green">
            <el-icon><Checked /></el-icon>已发布，学生可在成绩单中查看。
          </div>
          <div v-else class="cc-tip tip-amber">
            <el-icon><EditPen /></el-icon>草稿可修改，请补全全部学生的成绩后提交审核。
          </div>
          <div class="cc-foot">
            <span class="muted">{{ tc.semesterName }} · {{ tc.enrolledCount }} 名学生</span>
            <el-button :type="tc.gradeStatus === 'DRAFT' ? 'primary' : 'default'" round @click="goSheet(tc)">
              {{ cardAction(tc) }} <el-icon class="el-icon--right"><ArrowRight /></el-icon>
            </el-button>
          </div>
        </article>
      </div>
      <div v-else class="card empty-block">
        <el-icon><EditPen /></el-icon>
        <p>当前条件下没有教学班<br />请切换学期或清除筛选条件后再试。</p>
      </div>
    </div>
  </div>
</template>

<style scoped>
.status-tabs {
  display: flex;
  flex-wrap: wrap;
  gap: 5px;
  padding: 3px;
  border-radius: 11px;
  background: #f0ede5;
}

.status-tabs button {
  padding: 7px 11px;
  border: none;
  border-radius: 8px;
  color: var(--muted);
  background: transparent;
  font-size: 12px;
  cursor: pointer;
  transition: 0.18s ease;
}

.status-tabs button b {
  margin-left: 3px;
  color: inherit;
  font-weight: 600;
}

.status-tabs button.active {
  color: var(--ink);
  background: #fff;
  box-shadow: 0 2px 7px rgba(24, 49, 42, 0.08);
}

.result-note {
  color: var(--muted);
  font-size: 12px;
  white-space: nowrap;
}

.class-grid-wrap {
  min-height: 230px;
}

.class-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 18px;
}

.class-card {
  position: relative;
  display: flex;
  flex-direction: column;
  overflow: hidden;
  padding: 23px 24px 20px;
  transition: 0.22s ease;
}

.class-card:hover {
  box-shadow: var(--shadow);
  transform: translateY(-2px);
}

.cc-ribbon {
  position: absolute;
  top: 0;
  bottom: 0;
  left: 0;
  width: 4px;
  background: #cbbfa9;
}

.ribbon-submitted { background: #6a96be; }
.ribbon-published { background: #42947e; }

.cc-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
}

.cc-head > div {
  display: flex;
  flex-wrap: wrap;
  gap: 7px;
}

.category-pill {
  border-color: transparent;
  background: #f6f2e8;
}

.cc-code {
  color: #a0aaa5;
  font-size: 10px;
}

.class-card h3 {
  margin: 17px 0 5px;
  color: var(--ink);
  font-family: var(--font-serif);
  font-size: 23px;
  font-weight: 700;
  line-height: 1.35;
}

.cc-class {
  margin: 0 0 17px;
  color: var(--text-2);
  font-size: 12px;
}

.cc-class span {
  color: var(--muted);
}

.cc-info-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 12px 20px;
  margin-bottom: 20px;
  padding: 15px 16px;
  border-radius: 12px;
  background: #faf8f2;
}

.cc-info-grid span {
  display: block;
  margin-bottom: 4px;
  color: var(--muted);
  font-size: 10px;
}

.cc-info-grid strong {
  display: block;
  color: var(--text-2);
  font-size: 11px;
  font-weight: 500;
  line-height: 1.5;
}

.cc-progress {
  margin-bottom: 12px;
}

.progress-copy {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  margin-bottom: 7px;
  color: var(--muted);
  font-size: 11px;
}

.progress-copy b {
  color: var(--text-2);
  font-weight: 600;
}

.progress-track {
  height: 8px;
  overflow: hidden;
  border-radius: 8px;
  background: #f0ede5;
}

.progress-fill {
  height: 100%;
  border-radius: inherit;
  background: linear-gradient(90deg, #d7b273, #c6944b);
  transition: width 0.5s ease;
}

.fill-submitted { background: linear-gradient(90deg, #84a8cb, #4c7da8); }
.fill-published { background: linear-gradient(90deg, #62b49e, #23806a); }

.cc-remark {
  margin-bottom: 11px;
  padding: 10px 12px;
  border: 1px solid #eedcc2;
  border-radius: 10px;
  color: #77562a;
  background: #fcf5e9;
  font-size: 11px;
  line-height: 1.55;
}

.cc-remark strong {
  display: block;
  margin-bottom: 2px;
  font-weight: 600;
}

.cc-tip {
  display: flex;
  align-items: center;
  gap: 6px;
  margin-bottom: 12px;
  font-size: 11px;
  line-height: 1.5;
}

.tip-blue { color: #4b7193; }
.tip-green { color: #2d7561; }
.tip-amber { color: #916a2e; }

.cc-foot {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  margin-top: auto;
  padding-top: 14px;
  border-top: 1px solid #f0ece3;
  font-size: 11px;
}

@media (max-width: 1000px) {
  .class-grid {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 640px) {
  .cc-info-grid {
    grid-template-columns: 1fr;
    gap: 10px;
  }

  .cc-foot {
    align-items: flex-start;
    flex-direction: column;
  }

  .class-card {
    padding: 19px 18px 17px;
  }

  .cc-head {
    align-items: flex-start;
    flex-direction: column;
  }
}
</style>
