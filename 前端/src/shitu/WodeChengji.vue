<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { ArrowRight, Document, Medal, Reading, Tickets, TrendCharts } from '@element-plus/icons-vue'
import PageHeader from '../zujian/YemianBiaoti.vue'
import StatCard from '../zujian/TongjiKapian.vue'
import { http, errorMessage } from '../jiekou/Qingqiu'
import type { MyGrade, Semester, Transcript } from '../Leixing'
import { CATEGORY_LABELS, gradeTone } from '../gongju/Changliang'
import { compactScore, formatDateTime, percentText, scoreText } from '../gongju/Geshihua'

const router = useRouter()
const loading = ref(true)
const listLoading = ref(false)
const semesters = ref<Semester[]>([])
const transcript = ref<Transcript | null>(null)
const grades = ref<MyGrade[]>([])
const selectedSemesterId = ref<number | undefined>(undefined)

const filterLabel = computed(() => {
  if (!selectedSemesterId.value) return '全部已发布课程'
  return semesters.value.find((semester) => semester.id === selectedSemesterId.value)?.name || '当前筛选'
})

onMounted(async () => {
  try {
    const [semesterList, transcriptData] = await Promise.all([
      http.get<Semester[]>('/semesters'),
      http.get<Transcript>('/my/transcript'),
    ])
    semesters.value = semesterList
    transcript.value = transcriptData
    selectedSemesterId.value = semesterList.find((semester) => semester.current)?.id || transcriptData.semesters[0]?.semesterId
    await loadGrades()
  } catch (error) {
    ElMessage.error(errorMessage(error))
  } finally {
    loading.value = false
  }
})

async function loadGrades() {
  listLoading.value = true
  try {
    grades.value = await http.get<MyGrade[]>('/my/grades', { semesterId: selectedSemesterId.value })
  } catch (error) {
    ElMessage.error(errorMessage(error))
  } finally {
    listLoading.value = false
  }
}

function gradeToneFor(score: number): string {
  return gradeTone(score)
}
</script>

<template>
  <div class="page">
    <PageHeader
      eyebrow="MY GRADES"
      title="我的成绩"
      subtitle="这里只展示教务审核通过并已发布的课程成绩。若本学期课程尚未公布，请耐心等待任课教师提交与教务审核。"
    >
      <template #actions>
        <el-button round :icon="Document" @click="router.push('/transcript')">查看成绩单</el-button>
        <el-button type="primary" round :icon="Tickets" @click="router.push('/schedule')">我的课表</el-button>
      </template>
    </PageHeader>

    <div v-if="loading && !transcript" class="card card-pad"><el-skeleton :rows="8" animated /></div>

    <template v-else-if="transcript">
      <div class="stat-grid">
        <StatCard label="平均绩点" :value="Number(transcript.gpa).toFixed(2)" hint="已发布课程按学分加权计算" :icon="Medal" tone="jade" />
        <StatCard label="加权平均分" :value="scoreText(transcript.averageScore)" hint="百分制，按课程学分加权" :icon="TrendCharts" tone="blue" suffix="分" />
        <StatCard label="已获学分" :value="compactScore(transcript.earnedCredits)" :hint="`已修读 ${compactScore(transcript.attemptedCredits)} 学分`" :icon="Reading" tone="gold" suffix="学分" />
        <StatCard label="已修课程" :value="transcript.courseCount" :hint="`通过 ${transcript.passedCourses} 门 · 不及格 ${transcript.failedCourses} 门`" :icon="Tickets" tone="clay" suffix="门" />
      </div>

      <section class="filter-bar grade-filter">
        <el-select v-model="selectedSemesterId" placeholder="全部学期" clearable style="width: 260px" @change="loadGrades">
          <el-option v-for="semester in semesters" :key="semester.id" :label="`${semester.name}${semester.current ? ' · 当前' : ''}`" :value="semester.id" />
        </el-select>
        <button type="button" class="all-chip" :class="{ active: !selectedSemesterId }" @click="selectedSemesterId = undefined; loadGrades()">全部学期</button>
        <span class="filter-spacer" />
        <span class="result-note">{{ filterLabel }} · 共 {{ grades.length }} 门课程</span>
      </section>

      <div v-loading="listLoading" class="grades-area">
        <div v-if="grades.length" class="grade-card-grid">
          <article v-for="grade in grades" :key="grade.id" class="grade-card card">
            <div class="gc-top">
              <span class="gc-semester">{{ grade.semesterName }}</span>
              <span class="pill-soft">{{ CATEGORY_LABELS[grade.category] || grade.category }}</span>
            </div>
            <div class="gc-main">
              <div class="gc-course">
                <h3>{{ grade.courseName }}</h3>
                <p>{{ grade.teacherName }}老师 · {{ grade.courseCode }} · {{ grade.credits }} 学分</p>
              </div>
              <div class="gc-score-box" :class="`tone-${gradeToneFor(grade.totalScore)}`">
                <strong>{{ scoreText(grade.totalScore) }}</strong>
                <span>总评</span>
              </div>
            </div>
            <div class="gc-breakdown">
              <div>
                <span>平时 <small>{{ grade.usualWeight }}%</small></span>
                <strong>{{ scoreText(grade.usualScore) }}</strong>
              </div>
              <div>
                <span>期中 <small>{{ grade.midtermWeight }}%</small></span>
                <strong>{{ grade.midtermWeight > 0 ? scoreText(grade.midtermScore) : '—' }}</strong>
              </div>
              <div>
                <span>期末 <small>{{ grade.finalWeight }}%</small></span>
                <strong>{{ scoreText(grade.finalScore) }}</strong>
              </div>
              <div class="gc-point">
                <span>绩点 / 等级</span>
                <strong>{{ Number(grade.gradePoint).toFixed(2) }} <em>{{ grade.letterGrade }}</em></strong>
              </div>
            </div>
            <div class="gc-foot">
              <span>发布时间：{{ formatDateTime(grade.publishedAt) }}</span>
              <span v-if="grade.remark" class="gc-remark">备注：{{ grade.remark }}</span>
              <span v-else class="gc-pass"><i />已通过教务审核</span>
            </div>
          </article>
        </div>
        <div v-else class="card empty-block">
          <el-icon><Tickets /></el-icon>
          <p>{{ filterLabel }}暂时没有已发布的成绩<br />请等待任课教师提交、教务审核发布后再来查看。</p>
        </div>
      </div>
    </template>
  </div>
</template>

<style scoped>
.stat-grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 16px;
  margin-bottom: 18px;
}

.grade-filter {
  margin-bottom: 18px;
}

.all-chip {
  padding: 8px 14px;
  border: 1px solid var(--line);
  border-radius: 9px;
  color: var(--muted);
  background: #fff;
  font-size: 12px;
  cursor: pointer;
}

.all-chip.active,
.all-chip:hover {
  border-color: #a6c2b8;
  color: var(--jade);
  background: #eff7f4;
}

.result-note {
  color: var(--muted);
  font-size: 12px;
  white-space: nowrap;
}

.grades-area {
  min-height: 220px;
}

.grade-card-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 17px;
}

.grade-card {
  display: flex;
  flex-direction: column;
  padding: 20px 22px 16px;
  transition: 0.2s ease;
}

.grade-card:hover {
  box-shadow: var(--shadow);
  transform: translateY(-2px);
}

.gc-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  margin-bottom: 15px;
}

.gc-semester {
  color: var(--muted);
  font-size: 11px;
}

.gc-main {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 15px;
}

.gc-course {
  min-width: 0;
  flex: 1;
}

.gc-course h3 {
  margin: 0 0 6px;
  color: var(--ink);
  font-family: var(--font-serif);
  font-size: 21px;
  font-weight: 700;
  line-height: 1.4;
}

.gc-course p {
  margin: 0;
  color: var(--muted);
  font-size: 11px;
  line-height: 1.6;
}

.gc-score-box {
  display: flex;
  width: 79px;
  min-width: 79px;
  height: 73px;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  border-radius: 15px 15px 15px 5px;
  background: #f1efea;
}

.gc-score-box strong {
  font-family: var(--font-serif);
  font-size: 29px;
  font-weight: 700;
  line-height: 1;
}

.gc-score-box span {
  margin-top: 5px;
  font-size: 10px;
  opacity: 0.74;
}

.gc-breakdown {
  display: grid;
  grid-template-columns: repeat(3, 0.8fr) 1.45fr;
  gap: 7px;
  margin: 17px 0 15px;
  padding: 12px 13px;
  border-radius: 11px;
  background: #faf8f3;
}

.gc-breakdown > div {
  min-width: 0;
  padding-right: 6px;
  border-right: 1px solid #ece6da;
}

.gc-breakdown > div:last-child {
  padding-right: 0;
  border-right: none;
}

.gc-breakdown span {
  display: block;
  margin-bottom: 5px;
  color: var(--muted);
  font-size: 10px;
  white-space: nowrap;
}

.gc-breakdown span small {
  opacity: 0.7;
}

.gc-breakdown strong {
  color: var(--text-2);
  font-size: 14px;
  font-weight: 600;
}

.gc-point strong {
  color: var(--jade);
  font-size: 13px;
}

.gc-point em {
  margin-left: 5px;
  padding: 2px 5px;
  border-radius: 5px;
  color: #7b6336;
  background: #f5eedf;
  font-size: 10px;
  font-style: normal;
  font-weight: 400;
}

.gc-foot {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 6px 12px;
  margin-top: auto;
  color: #939f99;
  font-size: 10px;
}

.gc-pass {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  color: #3e816e;
}

.gc-pass i {
  width: 5px;
  height: 5px;
  border-radius: 50%;
  background: #4a9a83;
}

.gc-remark {
  color: #90662e;
}

@media (max-width: 1150px) {
  .stat-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

@media (max-width: 900px) {
  .grade-card-grid {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 560px) {
  .stat-grid {
    gap: 11px;
  }

  .grade-card {
    padding: 18px 16px 15px;
  }

  .gc-breakdown {
    grid-template-columns: repeat(3, 1fr);
  }

  .gc-point {
    grid-column: span 3;
    padding-top: 10px;
    border-top: 1px solid #ece6da;
  }

  .gc-breakdown > div:nth-child(3) {
    border-right: none;
  }
}

@media (max-width: 420px) {
  .stat-grid {
    grid-template-columns: 1fr;
  }
}
</style>
