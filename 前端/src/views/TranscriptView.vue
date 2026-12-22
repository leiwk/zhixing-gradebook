<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { ArrowLeft, Printer } from '@element-plus/icons-vue'
import PageHeader from '../components/PageHeader.vue'
import { http, errorMessage } from '../api/http'
import type { Transcript } from '../types'
import { CATEGORY_LABELS } from '../utils/constants'
import { compactScore, scoreText } from '../utils/format'

const router = useRouter()
const loading = ref(true)
const transcript = ref<Transcript | null>(null)
const generatedAt = new Date().toLocaleString('zh-CN', { hour12: false })

const summary = computed(() => transcript.value)

onMounted(async () => {
  try {
    transcript.value = await http.get<Transcript>('/my/transcript')
  } catch (error) {
    ElMessage.error(errorMessage(error))
  } finally {
    loading.value = false
  }
})

function printPage() {
  window.print()
}
</script>

<template>
  <div class="page transcript-page">
    <PageHeader
      eyebrow="OFFICIAL TRANSCRIPT"
      title="学业成绩单"
      subtitle="成绩单仅包含已审核发布的课程。可按学期查看修读情况，并支持直接打印或保存为 PDF。"
    >
      <template #actions>
        <el-button round :icon="ArrowLeft" @click="router.push('/my-grades')">返回我的成绩</el-button>
        <el-button type="primary" round :icon="Printer" @click="printPage">打印 / 保存 PDF</el-button>
      </template>
    </PageHeader>

    <div v-if="loading && !transcript" class="card card-pad"><el-skeleton :rows="10" animated /></div>

    <article v-else-if="transcript" class="transcript-sheet card">
      <header class="transcript-head">
        <div class="th-brand">
          <span class="th-mark">知</span>
          <div>
            <strong>知行成绩</strong>
            <small>ZHIXING GRADEBOOK · 江西理工大学工业软件学院</small>
          </div>
        </div>
        <div class="th-title">
          <h1>课程成绩单</h1>
          <span>UNDERGRADUATE ACADEMIC TRANSCRIPT</span>
        </div>
        <div class="th-ref">
          <small>成绩单编号</small>
          <b class="mono">ZX-{{ transcript.studentNo }}-2026</b>
        </div>
      </header>

      <section class="student-bio">
        <div class="bio-item"><span>姓名</span><strong>{{ transcript.studentName }}</strong></div>
        <div class="bio-item"><span>学号</span><strong class="mono">{{ transcript.studentNo }}</strong></div>
        <div class="bio-item"><span>专业</span><strong>{{ transcript.majorName }}</strong></div>
        <div class="bio-item"><span>行政班</span><strong>{{ transcript.className }}</strong></div>
        <div class="bio-item"><span>年级</span><strong>{{ transcript.gradeYear || '—' }} 级</strong></div>
      </section>

      <section class="summary-strip">
        <div class="summary-main">
          <span>累计平均绩点</span>
          <strong>{{ Number(transcript.gpa).toFixed(2) }}</strong>
          <small>GPA · 4.0 制</small>
        </div>
        <div><span>加权平均分</span><strong>{{ scoreText(transcript.averageScore) }}</strong></div>
        <div><span>已获学分</span><strong>{{ compactScore(transcript.earnedCredits) }}<small> / {{ compactScore(transcript.attemptedCredits) }}</small></strong></div>
        <div><span>已修课程</span><strong>{{ transcript.courseCount }}<small> 门</small></strong></div>
        <div><span>不及格课程</span><strong :class="{ 'has-fail': transcript.failedCourses > 0 }">{{ transcript.failedCourses }}<small> 门</small></strong></div>
      </section>

      <template v-if="transcript.semesters.length">
        <section v-for="semester in transcript.semesters" :key="semester.semesterId" class="semester-block">
          <div class="semester-head">
            <div>
              <span class="sem-dot" />
              <h2>{{ semester.semesterName }}</h2>
              <small class="mono">{{ semester.semesterCode }}</small>
            </div>
            <div class="semester-stats">
              <span>学期绩点 <b>{{ Number(semester.gpa).toFixed(2) }}</b></span>
              <span>平均分 <b>{{ scoreText(semester.averageScore) }}</b></span>
              <span>学分 <b>{{ compactScore(semester.earnedCredits) }} / {{ compactScore(semester.attemptedCredits) }}</b></span>
            </div>
          </div>
          <div class="transcript-table-wrap">
            <table class="transcript-table">
              <thead>
                <tr>
                  <th class="col-course">课程名称</th>
                  <th>课程性质</th>
                  <th class="num">学分</th>
                  <th class="num">平时</th>
                  <th class="num">期中</th>
                  <th class="num">期末</th>
                  <th class="num">总评</th>
                  <th class="num">绩点</th>
                  <th>等级</th>
                  <th>任课教师</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="grade in semester.grades" :key="grade.id">
                  <td>
                    <strong>{{ grade.courseName }}</strong>
                    <small class="mono">{{ grade.courseCode }}</small>
                  </td>
                  <td>{{ CATEGORY_LABELS[grade.category] || grade.category }}</td>
                  <td class="num">{{ compactScore(grade.credits) }}</td>
                  <td class="num">{{ scoreText(grade.usualScore) }}</td>
                  <td class="num">{{ grade.midtermWeight > 0 ? scoreText(grade.midtermScore) : '—' }}</td>
                  <td class="num">{{ scoreText(grade.finalScore) }}</td>
                  <td class="num score-strong" :class="{ 'is-fail': grade.totalScore < 60 }">{{ scoreText(grade.totalScore) }}</td>
                  <td class="num">{{ Number(grade.gradePoint).toFixed(2) }}</td>
                  <td>{{ grade.letterGrade }}</td>
                  <td>{{ grade.teacherName }}</td>
                </tr>
              </tbody>
            </table>
          </div>
        </section>
      </template>
      <div v-else class="empty-block">
        <p>目前尚无可展示的已发布课程成绩。<br />待教务审核发布后，成绩单会自动更新。</p>
      </div>

      <footer class="transcript-foot">
        <div class="grade-rule">
          <strong>绩点换算说明</strong>
          <p>百分制总评 90–100 为优秀（绩点 4.0），80–89 为良好（3.0），70–79 为中等（2.0），60–69 为及格（1.0），60 分以下为不及格（0）。总评按课程平时、期中、期末成绩权重计算，保留两位小数。平均绩点与平均分为已发布课程的学分加权结果。</p>
        </div>
        <div class="foot-meta">
          <div><span>生成时间</span><b>{{ generatedAt }}</b></div>
          <div><span>成绩范围</span><b>仅限已审核发布的课程</b></div>
          <div class="foot-seal">知行成绩<br /><small>教务专用</small></div>
        </div>
      </footer>
    </article>
  </div>
</template>

<style scoped>
.transcript-sheet {
  padding: 0;
  overflow: hidden;
}

.transcript-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 20px;
  padding: 28px 32px 23px;
  color: #fff;
  background:
    radial-gradient(circle at 88% 5%, rgba(229, 191, 124, 0.22), transparent 18rem),
    linear-gradient(115deg, #173d33, #1e5749);
}

.th-brand {
  display: flex;
  align-items: center;
  gap: 11px;
  flex: 1;
}

.th-mark {
  display: grid;
  width: 39px;
  height: 39px;
  flex: 0 0 39px;
  place-items: center;
  border: 1px solid rgba(255, 255, 255, 0.3);
  border-radius: 12px 12px 12px 4px;
  color: #193f34;
  background: linear-gradient(145deg, #f5ebd6, #ddbf88);
  font-family: var(--font-serif);
  font-size: 23px;
  font-weight: 700;
}

.th-brand strong {
  display: block;
  font-family: var(--font-serif);
  font-size: 19px;
  letter-spacing: 0.1em;
}

.th-brand small {
  display: block;
  margin-top: 3px;
  color: rgba(255, 255, 255, 0.44);
  font-size: 8px;
  letter-spacing: 0.08em;
}

.th-title {
  flex: 0 0 auto;
  text-align: center;
}

.th-title h1 {
  margin: 0;
  font-family: var(--font-serif);
  font-size: 29px;
  font-weight: 700;
  letter-spacing: 0.13em;
}

.th-title span {
  display: block;
  margin-top: 4px;
  color: rgba(255, 255, 255, 0.45);
  font-size: 8px;
  letter-spacing: 0.18em;
}

.th-ref {
  flex: 1;
  text-align: right;
}

.th-ref small {
  display: block;
  color: rgba(255, 255, 255, 0.42);
  font-size: 9px;
}

.th-ref b {
  display: block;
  margin-top: 5px;
  color: #e7c78e;
  font-size: 11px;
  font-weight: 500;
}

.student-bio {
  display: grid;
  grid-template-columns: repeat(5, 1fr);
  gap: 10px 22px;
  padding: 19px 32px;
  border-bottom: 1px solid var(--line);
  background: #fcfaf5;
}

.bio-item span {
  display: block;
  margin-bottom: 4px;
  color: var(--muted);
  font-size: 10px;
  letter-spacing: 0.05em;
}

.bio-item strong {
  display: block;
  color: var(--ink);
  font-size: 13px;
  font-weight: 600;
}

.summary-strip {
  display: grid;
  grid-template-columns: 1.25fr repeat(4, 1fr);
  margin: 22px 32px 7px;
  border: 1px solid #e4dccd;
  border-radius: 14px;
  background: #fbf8f2;
}

.summary-strip > div {
  padding: 15px 17px;
  border-right: 1px solid #ece5d8;
}

.summary-strip > div:last-child {
  border-right: none;
}

.summary-strip span {
  display: block;
  color: var(--muted);
  font-size: 10px;
}

.summary-strip strong {
  display: block;
  margin-top: 5px;
  color: var(--ink);
  font-family: var(--font-serif);
  font-size: 22px;
  font-weight: 700;
  line-height: 1.2;
}

.summary-strip strong small {
  color: var(--muted);
  font-family: var(--font-sans);
  font-size: 10px;
  font-weight: 400;
}

.summary-strip strong.has-fail {
  color: var(--danger);
}

.summary-main {
  color: #fff;
  background: linear-gradient(135deg, #1e5c4d, #1a473c);
  border-radius: 13px 0 0 13px;
}

.summary-main span {
  color: rgba(255, 255, 255, 0.62);
}

.summary-main strong {
  color: #f1d49b;
  font-size: 33px;
}

.summary-main small {
  display: block;
  margin-top: 4px;
  color: rgba(255, 255, 255, 0.42);
  font-size: 9px;
  letter-spacing: 0.08em;
}

.semester-block {
  padding: 23px 32px 0;
}

.semester-block:last-of-type {
  padding-bottom: 5px;
}

.semester-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 15px;
  margin-bottom: 11px;
}

.semester-head > div:first-child {
  display: flex;
  align-items: center;
  gap: 8px;
  min-width: 0;
}

.sem-dot {
  width: 6px;
  height: 18px;
  border-radius: 5px;
  background: var(--gold);
}

.semester-head h2 {
  margin: 0;
  color: var(--ink);
  font-family: var(--font-serif);
  font-size: 17px;
  font-weight: 700;
}

.semester-head > div:first-child > small {
  color: var(--muted);
  font-size: 10px;
}

.semester-stats {
  display: flex;
  flex-wrap: wrap;
  justify-content: flex-end;
  gap: 5px 17px;
  color: var(--muted);
  font-size: 10px;
}

.semester-stats b {
  margin-left: 3px;
  color: var(--text-2);
  font-weight: 600;
}

.transcript-table-wrap {
  width: 100%;
  overflow-x: auto;
}

.transcript-table {
  width: 100%;
  min-width: 760px;
  border-collapse: collapse;
  font-size: 11px;
}

.transcript-table th {
  padding: 9px 9px;
  color: #74817b;
  background: #f6f3ec;
  font-size: 10px;
  font-weight: 600;
  text-align: left;
  white-space: nowrap;
}

.transcript-table th:first-child {
  border-radius: 8px 0 0 8px;
}

.transcript-table th:last-child {
  border-radius: 0 8px 8px 0;
}

.transcript-table td {
  padding: 11px 9px;
  border-bottom: 1px solid #f0ece4;
  color: var(--text-2);
  line-height: 1.5;
  vertical-align: middle;
}

.transcript-table tbody tr:last-child td {
  border-bottom: none;
}

.transcript-table td strong {
  display: block;
  color: var(--text);
  font-size: 12px;
  font-weight: 600;
}

.transcript-table td small {
  display: block;
  margin-top: 2px;
  color: #9ba6a1;
  font-size: 9px;
}

.transcript-table .num {
  text-align: center;
  white-space: nowrap;
}

.transcript-table .col-course {
  min-width: 170px;
}

.transcript-table .score-strong {
  color: var(--ink);
  font-family: var(--font-serif);
  font-size: 15px;
  font-weight: 700;
}

.transcript-table .score-strong.is-fail {
  color: var(--danger);
}

.transcript-foot {
  margin: 15px 32px 0;
  padding: 19px 0 25px;
  border-top: 1px solid var(--line);
}

.grade-rule strong {
  color: var(--text-2);
  font-size: 11px;
}

.grade-rule p {
  max-width: 780px;
  margin: 6px 0 15px;
  color: var(--muted);
  font-size: 10px;
  line-height: 1.8;
}

.foot-meta {
  display: flex;
  align-items: center;
  gap: 35px;
  color: var(--muted);
  font-size: 10px;
}

.foot-meta > div > span {
  display: block;
  margin-bottom: 3px;
  color: #9ca6a1;
}

.foot-meta b {
  color: var(--text-2);
  font-weight: 500;
}

.foot-seal {
  display: grid;
  width: 59px;
  height: 59px;
  margin-left: auto;
  place-items: center;
  border: 2px solid rgba(170, 92, 58, 0.5);
  border-radius: 50%;
  color: rgba(160, 77, 47, 0.72);
  font-family: var(--font-serif);
  font-size: 12px;
  font-weight: 700;
  line-height: 1.2;
  text-align: center;
  transform: rotate(-8deg);
}

.foot-seal small {
  font-family: var(--font-sans);
  font-size: 8px;
  font-weight: 400;
}

@media (max-width: 1100px) {
  .transcript-head {
    flex-wrap: wrap;
  }

  .th-title {
    order: 3;
    width: 100%;
    padding-top: 5px;
    text-align: left;
  }

  .summary-strip {
    grid-template-columns: 1.25fr repeat(2, 1fr);
  }

  .summary-strip > div:nth-child(3) {
    border-right: none;
  }

  .summary-strip > div:nth-child(n+4) {
    border-top: 1px solid #ece5d8;
  }

  .summary-strip > div:nth-child(4) {
    border-radius: 0 0 0 13px;
  }
}

@media (max-width: 760px) {
  .transcript-head {
    padding: 22px 20px 18px;
  }

  .th-ref {
    flex-basis: 100%;
    text-align: left;
  }

  .student-bio {
    grid-template-columns: repeat(2, 1fr);
    padding: 16px 20px;
  }

  .summary-strip {
    grid-template-columns: 1fr 1fr;
    margin: 16px 20px 5px;
  }

  .summary-strip > div {
    border-right: none;
    border-bottom: 1px solid #ece5d8;
  }

  .summary-strip > div:nth-child(odd) {
    border-right: 1px solid #ece5d8;
  }

  .summary-strip > div:nth-child(3) {
    border-right: 1px solid #ece5d8;
  }

  .summary-main {
    border-radius: 13px 0 0 0;
  }

  .semester-block {
    padding: 19px 20px 0;
  }

  .semester-head {
    align-items: flex-start;
    flex-direction: column;
    gap: 8px;
  }

  .semester-stats {
    justify-content: flex-start;
  }

  .transcript-foot {
    margin: 12px 20px 0;
  }

  .foot-meta {
    align-items: flex-start;
    flex-wrap: wrap;
    gap: 13px 25px;
  }

  .foot-seal {
    margin-left: 0;
  }
}

@media print {
  @page {
    size: A4;
    margin: 12mm;
  }

  .transcript-sheet {
    width: 100%;
    border: none !important;
    border-radius: 0 !important;
  }

  .transcript-head {
    print-color-adjust: exact;
    -webkit-print-color-adjust: exact;
    padding: 20px 24px 17px;
  }

  .student-bio {
    padding: 13px 24px;
  }

  .summary-strip {
    margin-top: 14px;
    print-color-adjust: exact;
    -webkit-print-color-adjust: exact;
  }

  .semester-block {
    padding-right: 24px;
    padding-left: 24px;
    break-inside: avoid;
  }

  .transcript-foot {
    margin-right: 24px;
    margin-left: 24px;
  }
}
</style>
