<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { Calendar, Refresh } from '@element-plus/icons-vue'
import PageHeader from '../zujian/YemianBiaoti.vue'
import { http, errorMessage } from '../jiekou/Qingqiu'
import type { PageResult, Semester, TeachingClass } from '../Leixing'
import { CATEGORY_LABELS, WEEKDAY_NAMES } from '../gongju/Changliang'
import { compactScore } from '../gongju/Geshihua'

const loading = ref(true)
const semesters = ref<Semester[]>([])
const selectedSemesterId = ref<number | undefined>(undefined)
const courses = ref<TeachingClass[]>([])
const periodRows = [[1, 2], [3, 4], [5, 6], [7, 8]]
const days = [1, 2, 3, 4, 5]

const currentSemester = computed(() => semesters.value.find((semester) => semester.id === selectedSemesterId.value))
const totalCredits = computed(() => new Set(courses.value.map((course) => course.courseId)).size
  ? Array.from(new Set(courses.value.map((course) => course.courseId))).reduce((sum, id) => {
      const course = courses.value.find((item) => item.courseId === id)
      return sum + (course?.credits || 0)
    }, 0)
  : 0)

onMounted(async () => {
  try {
    semesters.value = await http.get<Semester[]>('/semesters')
    selectedSemesterId.value = semesters.value.find((semester) => semester.current)?.id
    await load()
  } catch (error) {
    ElMessage.error(errorMessage(error))
  } finally {
    loading.value = false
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
    courses.value = result.items
  } catch (error) {
    ElMessage.error(errorMessage(error))
  } finally {
    loading.value = false
  }
}

function coursesAt(weekday: number, start: number, end: number): TeachingClass[] {
  return courses.value.filter((course) => course.weekday === weekday
    && course.startSection <= end && course.endSection >= start)
}

function courseColor(id: number): string {
  return `tone-${id % 5}`
}
</script>

<template>
  <div class="page">
    <PageHeader
      eyebrow="WEEKLY SCHEDULE"
      title="我的课表"
      subtitle="根据本人所在行政班的教学班安排生成。课表含已发布、待审核与草稿课程，便于提前了解本学期学习安排。"
    >
      <template #actions>
        <el-select v-model="selectedSemesterId" placeholder="选择学期" style="width: 240px" @change="load">
          <el-option v-for="semester in semesters" :key="semester.id" :label="`${semester.name}${semester.current ? ' · 当前' : ''}`" :value="semester.id" />
        </el-select>
        <el-button round :icon="Refresh" :loading="loading" @click="load">刷新</el-button>
      </template>
    </PageHeader>

    <div class="schedule-summary">
      <div class="ss-main">
        <span class="ss-icon"><el-icon><Calendar /></el-icon></span>
        <div>
          <strong>{{ currentSemester?.name || '本学期' }} 课程表</strong>
          <p v-if="currentSemester">{{ currentSemester.startDate }} 至 {{ currentSemester.endDate }} · 共 {{ courses.length }} 个教学班安排</p>
        </div>
      </div>
      <div class="ss-stats">
        <div><span>课程门次</span><b>{{ courses.length }}</b></div>
        <div><span>涉及学分</span><b>{{ compactScore(totalCredits) }}</b></div>
        <div><span>教学周</span><b>16 周</b></div>
      </div>
    </div>

    <section v-loading="loading" class="timetable-card card">
      <div class="timetable-scroll">
        <div class="timetable-grid">
          <div class="tt-corner"><span>节次</span><small>TIME</small></div>
          <div v-for="day in days" :key="day" class="tt-day-head" :class="{ today: new Date().getDay() === day }">
            <strong>{{ WEEKDAY_NAMES[day] }}</strong>
            <small>{{ day <= 5 ? 'DAY ' + String(day).padStart(2, '0') : '' }}</small>
          </div>

          <template v-for="period in periodRows" :key="period[0]">
            <div class="tt-period">
              <strong>第 {{ period[0] }}–{{ period[1] }} 节</strong>
              <small>{{ period[0] === 1 ? '上午' : period[0] === 5 ? '下午' : period[0] === 7 ? '傍晚' : '上午' }}</small>
            </div>
            <div v-for="day in days" :key="`${day}-${period[0]}`" class="tt-cell" :class="{ empty: !coursesAt(day, period[0], period[1]).length }">
              <template v-if="coursesAt(day, period[0], period[1]).length">
                <article v-for="course in coursesAt(day, period[0], period[1])" :key="course.id" class="tt-course" :class="courseColor(course.id)">
                  <span class="tt-course-type">{{ CATEGORY_LABELS[course.courseCategory] || course.courseCategory }}</span>
                  <strong>{{ course.courseName }}</strong>
                  <p>{{ course.teacherName }}老师 · {{ course.classroom }}</p>
                  <small>第{{ course.startSection }}–{{ course.endSection }}节 · {{ course.weeks }}</small>
                </article>
              </template>
              <span v-else class="tt-empty">—</span>
            </div>
          </template>
        </div>
      </div>
      <footer class="timetable-foot">
        <span><i class="legend-dot dot-green" />课程已发布成绩</span>
        <span><i class="legend-dot dot-blue" />等待审核</span>
        <span><i class="legend-dot dot-amber" />教师录入中</span>
        <span class="foot-note">具体上课安排以教务处和任课教师最新通知为准</span>
      </footer>
    </section>

    <div v-if="!loading && courses.length === 0" class="card empty-block">
      <el-icon><Calendar /></el-icon>
      <p>所选学期暂无课表安排，请切换其他学期查看。</p>
    </div>
  </div>
</template>

<style scoped>
.schedule-summary {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 20px;
  margin-bottom: 18px;
  padding: 17px 21px;
  border: 1px solid var(--line);
  border-radius: var(--radius);
  background: linear-gradient(100deg, #ffffff, #fbf8f2);
  box-shadow: var(--shadow-sm);
}

.ss-main {
  display: flex;
  align-items: center;
  gap: 12px;
  min-width: 0;
}

.ss-icon {
  display: grid;
  width: 39px;
  height: 39px;
  flex: 0 0 39px;
  place-items: center;
  border-radius: 11px;
  color: #246957;
  background: #e4f1ed;
  font-size: 19px;
}

.ss-main strong {
  display: block;
  color: var(--ink);
  font-family: var(--font-serif);
  font-size: 17px;
  font-weight: 700;
}

.ss-main p {
  margin: 4px 0 0;
  color: var(--muted);
  font-size: 11px;
}

.ss-stats {
  display: flex;
  gap: 27px;
}

.ss-stats div {
  padding-left: 15px;
  border-left: 1px solid var(--line);
}

.ss-stats span {
  display: block;
  color: var(--muted);
  font-size: 10px;
}

.ss-stats b {
  display: block;
  margin-top: 3px;
  color: var(--ink);
  font-family: var(--font-serif);
  font-size: 21px;
  font-weight: 700;
}

.timetable-card {
  overflow: hidden;
}

.timetable-scroll {
  overflow-x: auto;
}

.timetable-grid {
  display: grid;
  min-width: 920px;
  grid-template-columns: 92px repeat(5, minmax(0, 1fr));
  background: #fff;
}

.tt-corner,
.tt-day-head,
.tt-period,
.tt-cell {
  border-right: 1px solid #eee9df;
  border-bottom: 1px solid #eee9df;
}

.tt-corner {
  display: flex;
  height: 64px;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  color: var(--muted);
  background: #f8f6f0;
  font-size: 12px;
}

.tt-corner small,
.tt-day-head small,
.tt-period small {
  margin-top: 3px;
  color: #a3ada8;
  font-size: 9px;
  letter-spacing: 0.1em;
}

.tt-day-head {
  display: flex;
  height: 64px;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  background: #f8f6f0;
}

.tt-day-head strong {
  color: var(--ink);
  font-family: var(--font-serif);
  font-size: 17px;
  font-weight: 700;
}

.tt-day-head.today strong {
  color: var(--jade);
}

.tt-day-head.today {
  background: #f0f7f4;
}

.tt-period {
  display: flex;
  min-height: 131px;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  background: #fcfbf8;
  text-align: center;
}

.tt-period strong {
  color: var(--text-2);
  font-size: 11px;
  font-weight: 500;
  white-space: nowrap;
}

.tt-cell {
  display: flex;
  min-height: 131px;
  align-items: stretch;
  justify-content: stretch;
  padding: 10px;
  gap: 7px;
}

.tt-cell.empty {
  align-items: center;
  justify-content: center;
  background: #fdfcf9;
}

.tt-empty {
  color: #d5d6d0;
  font-size: 14px;
}

.tt-course {
  display: flex;
  width: 100%;
  flex-direction: column;
  padding: 11px 11px 9px;
  border-left: 3px solid #3e927c;
  border-radius: 8px;
  background: #f0f8f5;
}

.tt-course.tone-1 {
  border-color: #c38358;
  background: #fcf3eb;
}

.tt-course.tone-2 {
  border-color: #6d93b9;
  background: #f1f6fb;
}

.tt-course.tone-3 {
  border-color: #b29b5a;
  background: #faf6e9;
}

.tt-course.tone-4 {
  border-color: #8b83b5;
  background: #f4f2fa;
}

.tt-course-type {
  margin-bottom: 7px;
  color: var(--muted);
  font-size: 9px;
  letter-spacing: 0.04em;
}

.tt-course strong {
  color: var(--ink);
  font-size: 13px;
  font-weight: 600;
  line-height: 1.45;
}

.tt-course p {
  margin: 6px 0 4px;
  color: var(--text-2);
  font-size: 10px;
  line-height: 1.5;
}

.tt-course small {
  margin-top: auto;
  color: var(--muted);
  font-size: 9px;
  line-height: 1.5;
}

.timetable-foot {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 9px 18px;
  padding: 13px 20px;
  color: var(--muted);
  background: #fbfaf6;
  font-size: 10px;
}

.timetable-foot span {
  display: inline-flex;
  align-items: center;
  gap: 5px;
}

.legend-dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
}

.dot-green { background: #3e927c; }
.dot-blue { background: #6d93b9; }
.dot-amber { background: #c38358; }

.foot-note {
  margin-left: auto;
}

@media (max-width: 800px) {
  .schedule-summary {
    align-items: flex-start;
    flex-direction: column;
  }

  .ss-stats {
    width: 100%;
    justify-content: space-between;
  }

  .ss-stats div {
    flex: 1;
  }
}

@media (max-width: 640px) {
  .timetable-foot {
    padding: 12px 15px;
  }

  .foot-note {
    width: 100%;
    margin-left: 0;
  }
}
</style>
