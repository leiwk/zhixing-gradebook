<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import {
  ArrowRight,
  Calendar,
  Checked,
  Collection,
  EditPen,
  Medal,
  Reading,
  School,
  Tickets,
  Timer,
  TrendCharts,
  User,
} from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import PageHeader from '../components/PageHeader.vue'
import StatCard from '../components/StatCard.vue'
import StatusTag from '../components/StatusTag.vue'
import { http, errorMessage } from '../api/http'
import { useAuthStore } from '../stores/auth'
import type { DashboardData } from '../types'
import {
  ACTION_LABELS,
  CATEGORY_LABELS,
  ROLE_LABELS,
  WEEKDAY_NAMES,
} from '../utils/constants'
import { dateRange, formatShortDate, greeting, percentText, scheduleText, scoreText } from '../utils/format'

const router = useRouter()
const auth = useAuthStore()
const data = ref<DashboardData | null>(null)
const loading = ref(true)
const greetingText = greeting()

const heroName = computed(() => auth.profile?.displayName || '')
const roleText = computed(() => ROLE_LABELS[data.value?.role || auth.profile?.role || ''] || '')
const stats = computed(() => data.value?.stats || {})
const distribution = computed(() => data.value?.distribution || [])
const maxDist = computed(() => Math.max(1, ...distribution.value.map((item) => item.count)))
const distColors = ['#1e6a58', '#519b8c', '#c7a05a', '#c9825e', '#bd4f45']
const gpaValue = computed(() => Number(stats.value.gpa || 0))
const gpaProgress = computed(() => Math.min(1, Math.max(0, gpaValue.value / 4)))
const gpaDash = computed(() => `${(gpaProgress.value * 289).toFixed(1)} 289`)

onMounted(load)

async function load() {
  loading.value = true
  try {
    data.value = await http.get<DashboardData>('/dashboard')
  } catch (error) {
    ElMessage.error(errorMessage(error))
  } finally {
    loading.value = false
  }
}

function go(path: string) {
  router.push(path)
}

function goSheet(id: number) {
  router.push(`/classes/${id}/grades`)
}

function actionLabel(code: string): string {
  return ACTION_LABELS[code] || code
}

function teacherStatusHint(status: string): string {
  if (status === 'DRAFT') return '录入成绩'
  if (status === 'SUBMITTED') return '查看进度'
  return '查看成绩'
}
</script>

<template>
  <div class="page dashboard-page">
    <div v-if="loading && !data" class="dashboard-skeleton">
      <el-skeleton :rows="8" animated />
    </div>

    <template v-else-if="data">
      <!-- ============================== 管理员 / 教务 ============================== -->
      <template v-if="data.role === 'ADMIN' || data.role === 'ACADEMIC'">
        <PageHeader
          eyebrow="ACADEMIC OPERATIONS"
          :title="`${greetingText}，${heroName}`"
          :subtitle="`${roleText}工作台 · ${data.currentSemester?.name || '当前学期'}，教学运行数据一览。`"
        >
          <template #actions>
            <el-button v-if="data.role === 'ACADEMIC'" type="primary" round @click="go('/review')">
              <el-icon><EditPen /></el-icon>处理成绩审核
            </el-button>
            <el-button v-else round @click="go('/base/students')">
              <el-icon><User /></el-icon>学生档案
            </el-button>
            <el-button round @click="go('/analytics')">
              <el-icon><TrendCharts /></el-icon>成绩分析
            </el-button>
          </template>
        </PageHeader>

        <section class="hero hero-manager">
          <div class="hero-copy">
            <div class="hero-kicker">CURRENT SEMESTER</div>
            <h2>{{ data.currentSemester?.name }}</h2>
            <p>
              {{ data.currentSemester ? dateRange(data.currentSemester.startDate, data.currentSemester.endDate) : '尚未设置当前学期' }}
              · 共开设 {{ stats.currentOfferings || 0 }} 个教学班
            </p>
            <div class="hero-chips">
              <span><i class="dot dot-amber"></i>草稿 {{ stats.draftCount || 0 }}</span>
              <span><i class="dot dot-blue"></i>待审核 {{ stats.submittedCount || 0 }}</span>
              <span><i class="dot dot-green"></i>已发布 {{ stats.publishedCount || 0 }}</span>
            </div>
          </div>
          <div class="hero-seal">
            <span>教务运行</span>
            <strong>{{ data.currentSemester?.code || '—' }}</strong>
            <small>TEACHING & QUALITY</small>
          </div>
        </section>

        <div class="stat-grid manager-stats">
          <StatCard label="在校学生" :value="stats.students || 0" :hint="`${stats.majors || 0} 个专业 · ${stats.classes || 0} 个行政班`" :icon="User" tone="jade" suffix="人" />
          <StatCard label="本学期教学班" :value="stats.currentOfferings || 0" :hint="`覆盖 ${stats.teachers || 0} 位教师 · ${stats.courses || 0} 门课程`" :icon="Collection" tone="blue" suffix="个" />
          <StatCard label="待审核成绩" :value="stats.pendingReview || 0" hint="已提交、等待教务审核发布" :icon="EditPen" tone="clay" suffix="个" />
          <StatCard label="已发布教学班" :value="stats.publishedCount || 0" hint="学生当前可在成绩单中查询" :icon="Checked" tone="gold" suffix="个" />
        </div>

        <div class="manager-grid">
          <section class="card card-pad pending-card">
            <div class="section-heading">
              <div>
                <h3>待审核成绩</h3>
                <p>按提交时间排序，先提交先处理</p>
              </div>
              <el-button v-if="data.role === 'ACADEMIC'" text type="primary" @click="go('/review')">
                全部待审核 <el-icon class="el-icon--right"><ArrowRight /></el-icon>
              </el-button>
            </div>
            <div v-if="data.pendingClasses?.length" class="pending-list">
              <div v-for="tc in data.pendingClasses" :key="tc.id" class="pending-row">
                <span class="pending-index">{{ String(tc.id).slice(-2) }}</span>
                <div class="pending-main">
                  <div class="cell-main">{{ tc.courseName }}</div>
                  <div class="cell-sub">{{ tc.className }} · {{ tc.teacherName }} · {{ formatShortDate(tc.submittedAt) }} 提交</div>
                </div>
                <span class="pill-soft">{{ tc.enteredCount }}/{{ tc.enrolledCount }} 人</span>
                <el-button v-if="data.role === 'ACADEMIC'" size="small" type="primary" plain round @click="goSheet(tc.id)">去审核</el-button>
                <el-button v-else size="small" round @click="goSheet(tc.id)">查看</el-button>
              </div>
            </div>
            <div v-else class="empty-block">
              <el-icon><Checked /></el-icon>
              <p>当前没有待审核的教学班，成绩审核队列已清空。</p>
            </div>
          </section>

          <section class="card card-pad quality-card">
            <div class="section-heading">
              <div>
                <h3>教学质量速览</h3>
                <p>仅统计本学期已发布成绩</p>
              </div>
              <TrendCharts class="heading-icon" />
            </div>
            <div class="quality-numbers">
              <div>
                <span>平均分</span>
                <strong>{{ scoreText(stats.averageScore) }}</strong>
              </div>
              <div>
                <span>及格率</span>
                <strong>{{ percentText(stats.passRate) }}</strong>
              </div>
            </div>
            <div class="dist-list compact">
              <div v-for="(item, index) in distribution" :key="item.label" class="dist-row">
                <span class="dist-label">{{ item.label }}</span>
                <div class="dist-track">
                  <div class="dist-fill" :style="{ width: `${(item.count / maxDist) * 100}%`, background: distColors[index % distColors.length] }" />
                </div>
                <span class="dist-value">{{ item.count }}<small> 人</small></span>
              </div>
            </div>
          </section>
        </div>

        <section class="card card-pad activity-card">
          <div class="section-heading">
            <div>
              <h3>最近动态</h3>
              <p>来自成绩管理、基础数据与系统认证的操作记录</p>
            </div>
            <el-button v-if="data.role === 'ADMIN'" text type="primary" @click="go('/system/logs')">
              全部日志 <el-icon class="el-icon--right"><ArrowRight /></el-icon>
            </el-button>
          </div>
          <div v-if="data.recentLogs?.length" class="activity-list">
            <div v-for="log in data.recentLogs" :key="log.id" class="activity-row">
              <div class="activity-time">{{ formatShortDate(log.createdAt) }}</div>
              <span class="activity-dot" />
              <div class="activity-body">
                <strong>{{ actionLabel(log.action) }}</strong>
                <p>{{ log.detail }}</p>
              </div>
              <span class="pill-soft">{{ log.module }}</span>
              <span class="activity-user">{{ log.username || 'system' }}</span>
            </div>
          </div>
          <div v-else class="empty-block"><p>暂无操作动态</p></div>
        </section>
      </template>

      <!-- ============================== 教师 ============================== -->
      <template v-else-if="data.role === 'TEACHER'">
        <PageHeader
          eyebrow="TEACHING DESK"
          :title="`${greetingText}，${heroName}老师`"
          :subtitle="`${data.currentSemester?.name || '当前学期'} · 这里是你本学期的教学班与成绩录入进度。`"
        >
          <template #actions>
            <el-button round @click="go('/analytics')"><el-icon><TrendCharts /></el-icon>查看成绩分析</el-button>
            <el-button type="primary" round @click="load"><el-icon><Reading /></el-icon>刷新进度</el-button>
          </template>
        </PageHeader>

        <section class="hero hero-teacher">
          <div class="hero-copy">
            <div class="hero-kicker">TEACHING THIS TERM</div>
            <h2>认真对待每一分，<br />也认真对待每一份成长。</h2>
            <p v-if="data.currentSemester">{{ data.currentSemester.name }} · {{ dateRange(data.currentSemester.startDate, data.currentSemester.endDate) }}</p>
            <div class="hero-chips">
              <span><i class="dot dot-amber"></i>草稿 {{ stats.draftCount || 0 }}</span>
              <span><i class="dot dot-blue"></i>待审核 {{ stats.submittedCount || 0 }}</span>
              <span><i class="dot dot-green"></i>已发布 {{ stats.publishedCount || 0 }}</span>
            </div>
          </div>
          <div class="hero-seal teacher-seal">
            <span>本学期授课</span>
            <strong>{{ stats.myClasses || 0 }}<small> 个教学班</small></strong>
            <small>{{ stats.studentCount || 0 }} 人次选课</small>
          </div>
        </section>

        <div class="stat-grid">
          <StatCard label="待录入人次" :value="stats.pendingInput || 0" hint="草稿教学班中尚未完成的成绩记录" :icon="EditPen" tone="clay" suffix="条" />
          <StatCard label="待审核教学班" :value="stats.submittedCount || 0" hint="已提交，等待教务处审核" :icon="Timer" tone="blue" suffix="个" />
          <StatCard label="已发布教学班" :value="stats.publishedCount || 0" hint="已通过审核并面向学生发布" :icon="Checked" tone="jade" suffix="个" />
          <StatCard label="我的学生人次" :value="stats.studentCount || 0" hint="当前学期各教学班选课人数合计" :icon="User" tone="gold" suffix="人次" />
        </div>

        <div class="teacher-layout">
          <section class="class-panel">
            <div class="section-heading">
              <div>
                <h3>我的教学班</h3>
                <p>点击教学班卡片进入成绩录入或查看详情</p>
              </div>
              <el-button text type="primary" @click="go('/my-classes')">
                全部教学班 <el-icon class="el-icon--right"><ArrowRight /></el-icon>
              </el-button>
            </div>
            <div v-if="data.classes?.length" class="teacher-class-grid">
              <article v-for="tc in data.classes.slice(0, 6)" :key="tc.id" class="teacher-class-card card">
                <div class="tcc-top">
                  <StatusTag :status="tc.gradeStatus" />
                  <span class="pill-soft">{{ CATEGORY_LABELS[tc.courseCategory] || tc.courseCategory }}</span>
                </div>
                <h4>{{ tc.courseName }}</h4>
                <p class="tcc-class">{{ tc.className }} <span>· {{ tc.majorName }}</span></p>
                <div class="tcc-meta">
                  <span><el-icon><Timer /></el-icon>{{ scheduleText(tc) }}</span>
                  <span>{{ tc.weeks }} · {{ tc.credits }} 学分</span>
                </div>
                <div class="tcc-progress">
                  <div class="progress-copy">
                    <span>录入进度</span>
                    <b>{{ tc.enteredCount }} / {{ tc.enrolledCount }}</b>
                  </div>
                  <div class="progress-track"><div class="progress-fill" :style="{ width: `${tc.enrolledCount ? (tc.enteredCount / tc.enrolledCount) * 100 : 0}%` }" /></div>
                </div>
                <div v-if="tc.reviewRemark && tc.gradeStatus === 'DRAFT'" class="tcc-remark">审核意见：{{ tc.reviewRemark }}</div>
                <div class="tcc-foot">
                  <span class="muted">共 {{ tc.enrolledCount }} 名学生</span>
                  <el-button :type="tc.gradeStatus === 'DRAFT' ? 'primary' : 'default'" round size="small" @click="goSheet(tc.id)">
                    {{ teacherStatusHint(tc.gradeStatus) }} <el-icon class="el-icon--right"><ArrowRight /></el-icon>
                  </el-button>
                </div>
              </article>
            </div>
            <div v-else class="card empty-block">
              <el-icon><Reading /></el-icon>
              <p>本学期暂时没有安排给你的教学班。</p>
            </div>
          </section>

          <aside class="teacher-side">
            <section class="card card-pad">
              <div class="section-heading">
                <div>
                  <h3>我的成绩分布</h3>
                  <p>已发布 {{ stats.publishedCount || 0 }} 个教学班</p>
                </div>
              </div>
              <div class="quality-numbers">
                <div><span>平均分</span><strong>{{ scoreText(stats.averageScore) }}</strong></div>
                <div><span>及格率</span><strong>{{ percentText(stats.passRate) }}</strong></div>
              </div>
              <div class="dist-list compact">
                <div v-for="(item, index) in distribution" :key="item.label" class="dist-row">
                  <span class="dist-label">{{ item.label }}</span>
                  <div class="dist-track"><div class="dist-fill" :style="{ width: `${(item.count / maxDist) * 100}%`, background: distColors[index % distColors.length] }" /></div>
                  <span class="dist-value">{{ item.count }}</span>
                </div>
              </div>
            </section>
            <section class="card card-pad">
              <div class="section-heading"><div><h3>最近操作</h3><p>你本人的成绩相关操作记录</p></div></div>
              <div v-if="data.recentLogs?.length" class="mini-activity">
                <div v-for="log in data.recentLogs.slice(0, 4)" :key="log.id" class="mini-activity-row">
                  <span class="mini-dot" />
                  <div><strong>{{ actionLabel(log.action) }}</strong><p>{{ log.detail }}</p><small>{{ formatShortDate(log.createdAt) }}</small></div>
                </div>
              </div>
              <div v-else class="empty-block mini-empty"><p>暂无操作记录</p></div>
            </section>
          </aside>
        </div>
      </template>

      <!-- ============================== 学生 ============================== -->
      <template v-else-if="data.role === 'STUDENT'">
        <PageHeader
          eyebrow="MY LEARNING JOURNEY"
          :title="`${greetingText}，${data.studentInfo?.studentName || heroName}同学`"
          :subtitle="`${data.studentInfo?.majorName || ''} · ${data.studentInfo?.className || ''} · 学号 ${data.studentInfo?.studentNo || ''}`"
        >
          <template #actions>
            <el-button round @click="go('/schedule')"><el-icon><Calendar /></el-icon>我的课表</el-button>
            <el-button type="primary" round @click="go('/my-grades')"><el-icon><Tickets /></el-icon>查看全部成绩</el-button>
          </template>
        </PageHeader>

        <section class="student-banner">
          <div class="sb-copy">
            <div class="hero-kicker">SEMESTER OVERVIEW</div>
            <h2>每一步都算数，<br /><em>每一分都有回响。</em></h2>
            <p v-if="data.currentSemester">{{ data.currentSemester.name }} · {{ dateRange(data.currentSemester.startDate, data.currentSemester.endDate) }}</p>
            <div class="sb-chips">
              <span><i class="dot dot-green"></i>本学期 {{ stats.currentCourseCount || 0 }} 门课程</span>
              <span><i class="dot dot-gold"></i>已公布 {{ stats.publishedCurrentCount || 0 }} 门</span>
            </div>
          </div>
          <div class="gpa-orbit">
            <svg viewBox="0 0 130 130" aria-hidden="true">
              <circle cx="65" cy="65" r="46" class="ring-base" />
              <circle cx="65" cy="65" r="46" class="ring-value" :stroke-dasharray="gpaDash" />
            </svg>
            <div class="gpa-center"><strong>{{ gpaValue.toFixed(2) }}</strong><span>平均绩点</span></div>
            <div class="gpa-label"><Medal /> 学业档案</div>
          </div>
        </section>

        <div class="stat-grid student-stats">
          <StatCard label="加权平均分" :value="scoreText(stats.averageScore)" hint="已发布课程按学分加权" :icon="TrendCharts" tone="jade" suffix="分" />
          <StatCard label="已获学分" :value="scoreText(stats.earnedCredits)" :hint="`已修读 ${scoreText(stats.attemptedCredits)} 学分`" :icon="Medal" tone="gold" suffix="学分" />
          <StatCard label="已修读课程" :value="stats.courseCount || 0" :hint="`通过 ${stats.passedCourses || 0} 门`" :icon="Reading" tone="blue" suffix="门" />
          <StatCard label="不及格课程" :value="stats.failedCourses || 0" hint="请关注补考与重修通知" :icon="Tickets" tone="clay" suffix="门" />
        </div>

        <div class="student-grid">
          <section class="student-main">
            <div v-if="data.warnings?.length" class="warning-card">
              <div class="warning-icon">!</div>
              <div>
                <h4>学业提醒</h4>
                <p v-for="(warning, index) in data.warnings" :key="index">{{ warning }}</p>
              </div>
            </div>
            <div v-else-if="(stats.courseCount || 0) > 0" class="positive-card">
              <el-icon><Checked /></el-icon>
              <div><h4>学业状态良好</h4><p>目前已发布的课程全部达到及格线，继续保持你的学习节奏。</p></div>
            </div>

            <div class="section-heading upcoming-heading">
              <div>
                <h3>本学期课表</h3>
                <p>按星期与节次排列，点击可查看完整周课表</p>
              </div>
              <el-button text type="primary" @click="go('/schedule')">完整课表 <el-icon class="el-icon--right"><ArrowRight /></el-icon></el-button>
            </div>
            <div v-if="data.schedule?.length" class="schedule-list">
              <div v-for="tc in data.schedule" :key="tc.id" class="schedule-row card">
                <div class="schedule-day">
                  <span>{{ WEEKDAY_NAMES[tc.weekday] }}</span>
                  <strong>第{{ tc.startSection }}-{{ tc.endSection }}节</strong>
                </div>
                <div class="schedule-line" :class="`line-${tc.id % 4}`" />
                <div class="schedule-info">
                  <div class="flex-row flex-wrap">
                    <strong>{{ tc.courseName }}</strong>
                    <StatusTag :status="tc.gradeStatus" />
                  </div>
                  <p>{{ tc.teacherName }}老师 · {{ tc.classroom }} · {{ tc.weeks }}</p>
                </div>
                <span class="pill-soft">{{ tc.credits }} 学分</span>
              </div>
            </div>
            <div v-else class="card empty-block"><el-icon><Calendar /></el-icon><p>本学期暂无课表安排。</p></div>
          </section>

          <aside class="student-side">
            <section class="card card-pad">
              <div class="section-heading">
                <div><h3>最新成绩</h3><p>仅展示教务已审核发布的课程</p></div>
                <el-button text type="primary" @click="go('/my-grades')">全部</el-button>
              </div>
              <div v-if="data.recentGrades?.length" class="recent-grade-list">
                <button v-for="grade in data.recentGrades" :key="grade.id" class="recent-grade" type="button" @click="go('/my-grades')">
                  <span class="rg-score" :class="`rg-${grade.totalScore >= 90 ? 'green' : grade.totalScore >= 80 ? 'teal' : grade.totalScore >= 70 ? 'blue' : grade.totalScore >= 60 ? 'amber' : 'red'}`">{{ scoreText(grade.totalScore) }}</span>
                  <span class="rg-copy">
                    <strong>{{ grade.courseName }}</strong>
                    <small>{{ grade.semesterName }} · {{ grade.credits }} 学分 · {{ grade.letterGrade }}</small>
                  </span>
                  <el-icon class="rg-arrow"><ArrowRight /></el-icon>
                </button>
              </div>
              <div v-else class="empty-block mini-empty"><el-icon><Tickets /></el-icon><p>暂无可查询的已发布成绩</p></div>
            </section>

            <section class="student-quote-card">
              <div class="quote-eye">A NOTE FOR YOU</div>
              <p>“不积跬步，无以至千里；<br />不积小流，无以成江海。”</p>
              <small>愿你在每一次认真里，看见更远的地方。</small>
              <span class="quote-seal">知</span>
            </section>
          </aside>
        </div>
      </template>
    </template>
  </div>
</template>

<style scoped>
.dashboard-page {
  --dist-max: 1;
}

.dashboard-skeleton {
  padding: 12px;
  border-radius: var(--radius);
  background: #fff;
}

.hero {
  position: relative;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 25px;
  overflow: hidden;
  margin-bottom: 20px;
  padding: 28px 32px;
  border-radius: 23px;
  color: #fff;
  box-shadow: 0 16px 36px rgba(19, 54, 46, 0.13);
}

.hero::after {
  position: absolute;
  top: -160px;
  right: -60px;
  width: 420px;
  height: 420px;
  border: 1px solid rgba(255, 255, 255, 0.09);
  border-radius: 50%;
  box-shadow: 0 0 0 34px rgba(255, 255, 255, 0.025), 0 0 0 74px rgba(255, 255, 255, 0.018);
  content: "";
  pointer-events: none;
}

.hero-manager {
  background:
    radial-gradient(circle at 84% 0%, rgba(222, 184, 117, 0.23), transparent 21rem),
    linear-gradient(115deg, #1a4137 0%, #1d5548 57%, #236c5a 100%);
}

.hero-teacher {
  background:
    radial-gradient(circle at 88% 15%, rgba(236, 198, 134, 0.22), transparent 18rem),
    linear-gradient(110deg, #263d44 0%, #244e53 50%, #2c6a66 100%);
}

.hero-copy {
  position: relative;
  z-index: 1;
  min-width: 0;
}

.hero-kicker {
  color: rgba(232, 198, 140, 0.86);
  font-size: 10px;
  font-weight: 600;
  letter-spacing: 0.2em;
}

.hero h2 {
  margin: 8px 0 7px;
  font-family: var(--font-serif);
  font-size: clamp(23px, 2.5vw, 31px);
  font-weight: 700;
  letter-spacing: 0.03em;
  line-height: 1.42;
}

.hero p {
  margin: 0;
  color: rgba(255, 255, 255, 0.62);
  font-size: 12px;
}

.hero-chips {
  display: flex;
  flex-wrap: wrap;
  gap: 18px;
  margin-top: 19px;
  color: rgba(255, 255, 255, 0.8);
  font-size: 12px;
}

.hero-chips span {
  display: inline-flex;
  align-items: center;
  gap: 6px;
}

.dot {
  display: inline-block;
  width: 6px;
  height: 6px;
  border-radius: 50%;
}

.dot-amber { background: #e8ba6b; }
.dot-blue { background: #88b6dd; }
.dot-green { background: #7cd1ae; }
.dot-gold { background: #ddbf7d; }

.hero-seal {
  position: relative;
  z-index: 1;
  display: flex;
  width: 178px;
  min-width: 178px;
  height: 130px;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  border: 1px solid rgba(234, 208, 160, 0.35);
  border-radius: 17px;
  color: #e8c890;
  background: rgba(10, 34, 29, 0.2);
  text-align: center;
  transform: rotate(2deg);
}

.hero-seal span {
  color: rgba(255, 255, 255, 0.55);
  font-size: 11px;
  letter-spacing: 0.15em;
}

.hero-seal strong {
  margin: 8px 0 6px;
  color: #fff;
  font-family: var(--font-serif);
  font-size: 21px;
  font-weight: 600;
  letter-spacing: 0.01em;
  white-space: nowrap;
}

.hero-seal small {
  font-size: 9px;
  letter-spacing: 0.12em;
}

.teacher-seal strong {
  font-size: 36px;
  line-height: 1.1;
}

.teacher-seal strong small {
  font-family: var(--font-sans);
  font-size: 11px;
  font-weight: 400;
  letter-spacing: 0;
}

.stat-grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 16px;
  margin-bottom: 22px;
}

.manager-grid {
  display: grid;
  grid-template-columns: minmax(0, 1.45fr) minmax(300px, 0.85fr);
  gap: 18px;
  margin-bottom: 20px;
}

.pending-list {
  display: flex;
  flex-direction: column;
}

.pending-row {
  display: flex;
  align-items: center;
  gap: 13px;
  padding: 13px 0;
  border-bottom: 1px solid #f0ece3;
}

.pending-row:last-child {
  border-bottom: none;
  padding-bottom: 3px;
}

.pending-index {
  display: grid;
  width: 34px;
  height: 34px;
  flex: 0 0 34px;
  place-items: center;
  border-radius: 10px;
  color: #326756;
  background: #edf5f1;
  font-family: var(--font-serif);
  font-size: 15px;
}

.pending-main {
  min-width: 0;
  flex: 1;
}

.quality-card {
  background: linear-gradient(150deg, #fff 0%, #fbf7ef 100%);
}

.heading-icon {
  width: 23px;
  color: var(--gold);
}

.quality-numbers {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 12px;
  margin-bottom: 22px;
}

.quality-numbers > div {
  padding: 14px 15px;
  border: 1px solid #ede4d6;
  border-radius: 12px;
  background: rgba(255, 255, 255, 0.64);
}

.quality-numbers span {
  display: block;
  color: var(--muted);
  font-size: 11px;
}

.quality-numbers strong {
  display: block;
  margin-top: 4px;
  color: var(--ink);
  font-family: var(--font-serif);
  font-size: 25px;
  font-weight: 700;
}

.dist-list {
  display: flex;
  flex-direction: column;
  gap: 11px;
}

.dist-row {
  display: grid;
  grid-template-columns: 48px minmax(0, 1fr) 48px;
  align-items: center;
  gap: 10px;
}

.dist-label {
  color: var(--text-2);
  font-size: 12px;
}

.dist-track {
  height: 8px;
  overflow: hidden;
  border-radius: 8px;
  background: #f0ede5;
}

.dist-fill {
  height: 100%;
  border-radius: inherit;
  transition: width 0.6s ease;
}

.dist-value {
  color: var(--ink);
  font-size: 13px;
  font-weight: 600;
  text-align: right;
}

.dist-value small {
  color: var(--muted);
  font-size: 10px;
  font-weight: 400;
}

.dist-list.compact {
  gap: 9px;
}

.activity-row {
  display: flex;
  align-items: center;
  gap: 13px;
  padding: 11px 2px;
  border-bottom: 1px solid #f2eee6;
}

.activity-row:last-child {
  border-bottom: none;
  padding-bottom: 0;
}

.activity-time {
  width: 82px;
  flex: 0 0 82px;
  color: var(--muted);
  font-size: 11px;
}

.activity-dot {
  width: 7px;
  height: 7px;
  flex: 0 0 7px;
  border-radius: 50%;
  background: var(--jade);
  box-shadow: 0 0 0 4px var(--jade-soft);
}

.activity-body {
  min-width: 0;
  flex: 1;
}

.activity-body strong {
  color: var(--text);
  font-size: 12px;
  font-weight: 600;
}

.activity-body p {
  overflow: hidden;
  margin: 2px 0 0;
  color: var(--muted);
  font-size: 11px;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.activity-user {
  width: 92px;
  overflow: hidden;
  color: var(--muted);
  font-size: 11px;
  text-align: right;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.teacher-layout {
  display: grid;
  grid-template-columns: minmax(0, 1.45fr) minmax(300px, 0.8fr);
  gap: 20px;
  align-items: start;
}

.teacher-class-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 15px;
}

.teacher-class-card {
  display: flex;
  flex-direction: column;
  min-height: 280px;
  padding: 19px 19px 16px;
  transition: 0.2s ease;
}

.teacher-class-card:hover {
  box-shadow: var(--shadow);
  transform: translateY(-2px);
}

.tcc-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
}

.teacher-class-card h4 {
  margin: 17px 0 5px;
  color: var(--ink);
  font-family: var(--font-serif);
  font-size: 19px;
  font-weight: 700;
  line-height: 1.4;
}

.tcc-class {
  margin: 0 0 14px;
  color: var(--text-2);
  font-size: 12px;
}

.tcc-class span {
  color: var(--muted);
}

.tcc-meta {
  display: flex;
  flex-direction: column;
  gap: 6px;
  color: var(--muted);
  font-size: 11px;
  line-height: 1.5;
}

.tcc-meta span {
  display: flex;
  align-items: center;
  gap: 5px;
}

.tcc-progress {
  margin-top: auto;
  padding-top: 17px;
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
  height: 7px;
  overflow: hidden;
  border-radius: 7px;
  background: #f0ede5;
}

.progress-fill {
  height: 100%;
  border-radius: inherit;
  background: linear-gradient(90deg, #4d9b87, #1e6a58);
  transition: width 0.5s ease;
}

.tcc-remark {
  margin-top: 10px;
  padding: 7px 9px;
  border-radius: 7px;
  color: #8a642d;
  background: #fbf4e6;
  font-size: 10px;
  line-height: 1.5;
}

.tcc-foot {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  margin-top: 13px;
  font-size: 11px;
}

.teacher-side {
  display: flex;
  flex-direction: column;
  gap: 18px;
}

.mini-activity-row {
  display: flex;
  gap: 11px;
  padding: 10px 0;
  border-bottom: 1px solid #f1ede5;
}

.mini-activity-row:last-child {
  border-bottom: none;
  padding-bottom: 0;
}

.mini-dot {
  width: 6px;
  height: 6px;
  flex: 0 0 6px;
  margin-top: 5px;
  border-radius: 50%;
  background: var(--gold);
}

.mini-activity-row strong {
  color: var(--text);
  font-size: 12px;
  font-weight: 600;
}

.mini-activity-row p {
  margin: 3px 0;
  color: var(--muted);
  font-size: 11px;
  line-height: 1.55;
}

.mini-activity-row small {
  color: #a2aba7;
  font-size: 10px;
}

.mini-empty {
  padding: 20px 10px;
}

/* Student */
.student-banner {
  position: relative;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 24px;
  overflow: hidden;
  margin-bottom: 20px;
  padding: 30px 38px;
  border-radius: 24px;
  color: #fff;
  background:
    radial-gradient(circle at 75% 10%, rgba(229, 191, 124, 0.21), transparent 21rem),
    linear-gradient(120deg, #183e35 0%, #1b5246 50%, #277262 100%);
  box-shadow: 0 16px 36px rgba(19, 54, 46, 0.13);
}

.student-banner::before {
  position: absolute;
  top: -100px;
  right: 14%;
  width: 280px;
  height: 280px;
  border: 1px solid rgba(255, 255, 255, 0.09);
  border-radius: 50%;
  content: "";
}

.sb-copy {
  position: relative;
  z-index: 1;
}

.student-banner h2 {
  margin: 9px 0 8px;
  font-family: var(--font-serif);
  font-size: clamp(24px, 2.7vw, 34px);
  line-height: 1.45;
}

.student-banner h2 em {
  color: #e8c687;
  font-style: normal;
}

.student-banner p {
  margin: 0;
  color: rgba(255, 255, 255, 0.58);
  font-size: 12px;
}

.sb-chips {
  display: flex;
  flex-wrap: wrap;
  gap: 20px;
  margin-top: 19px;
  color: rgba(255, 255, 255, 0.78);
  font-size: 12px;
}

.sb-chips span {
  display: inline-flex;
  align-items: center;
  gap: 6px;
}

.gpa-orbit {
  position: relative;
  z-index: 1;
  width: 164px;
  height: 154px;
  flex: 0 0 164px;
}

.gpa-orbit svg {
  width: 130px;
  height: 130px;
  transform: rotate(-90deg);
}

.ring-base {
  fill: none;
  stroke: rgba(255, 255, 255, 0.12);
  stroke-width: 6;
}

.ring-value {
  fill: none;
  stroke: #e5c182;
  stroke-linecap: round;
  stroke-width: 6;
}

.gpa-center {
  position: absolute;
  top: 0;
  left: 0;
  display: flex;
  width: 130px;
  height: 130px;
  flex-direction: column;
  align-items: center;
  justify-content: center;
}

.gpa-center strong {
  color: #fff;
  font-family: var(--font-serif);
  font-size: 31px;
  font-weight: 700;
  line-height: 1;
}

.gpa-center span {
  margin-top: 7px;
  color: rgba(255, 255, 255, 0.55);
  font-size: 11px;
}

.gpa-label {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 5px;
  margin-top: -5px;
  color: #e5c182;
  font-size: 11px;
}

.gpa-label svg {
  width: 14px;
  height: 14px;
  transform: none;
}

.student-grid {
  display: grid;
  grid-template-columns: minmax(0, 1.35fr) minmax(300px, 0.8fr);
  gap: 20px;
  align-items: start;
}

.warning-card,
.positive-card {
  display: flex;
  gap: 13px;
  margin-bottom: 23px;
  padding: 15px 18px;
  border: 1px solid #f0dcc0;
  border-radius: var(--radius);
  color: #765324;
  background: #fdf7ec;
}

.positive-card {
  border-color: #d9e8e2;
  color: #2c6656;
  background: #eef7f4;
}

.warning-icon {
  display: grid;
  width: 28px;
  height: 28px;
  flex: 0 0 28px;
  place-items: center;
  border: 1px solid #d6ad6e;
  border-radius: 50%;
  font-family: Georgia, serif;
  font-size: 18px;
  font-weight: 700;
}

.warning-card h4,
.positive-card h4 {
  margin: 1px 0 5px;
  font-size: 13px;
  font-weight: 600;
}

.warning-card p,
.positive-card p {
  margin: 2px 0 0;
  font-size: 12px;
  line-height: 1.65;
}

.positive-card > .el-icon {
  margin-top: 2px;
  font-size: 25px;
}

.upcoming-heading {
  margin-top: 0;
}

.schedule-list {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.schedule-row {
  display: flex;
  align-items: center;
  gap: 15px;
  padding: 14px 17px;
}

.schedule-day {
  display: flex;
  width: 76px;
  flex: 0 0 76px;
  flex-direction: column;
  gap: 3px;
}

.schedule-day span {
  color: var(--ink);
  font-family: var(--font-serif);
  font-size: 17px;
  font-weight: 700;
}

.schedule-day strong {
  color: var(--muted);
  font-size: 10px;
  font-weight: 400;
}

.schedule-line {
  width: 3px;
  height: 36px;
  flex: 0 0 3px;
  border-radius: 4px;
  background: #3d937d;
}

.line-1 { background: #c18652; }
.line-2 { background: #6a8fb3; }
.line-3 { background: #b29b5a; }

.schedule-info {
  min-width: 0;
  flex: 1;
}

.schedule-info strong {
  color: var(--text);
  font-size: 14px;
  font-weight: 600;
}

.schedule-info p {
  overflow: hidden;
  margin: 4px 0 0;
  color: var(--muted);
  font-size: 11px;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.student-side {
  display: flex;
  flex-direction: column;
  gap: 18px;
}

.recent-grade-list {
  display: flex;
  flex-direction: column;
}

.recent-grade {
  display: flex;
  width: 100%;
  align-items: center;
  gap: 11px;
  padding: 11px 0;
  border: none;
  border-bottom: 1px solid #f0ece3;
  text-align: left;
  background: transparent;
  cursor: pointer;
}

.recent-grade:last-child {
  border-bottom: none;
  padding-bottom: 2px;
}

.rg-score {
  display: grid;
  width: 46px;
  height: 44px;
  flex: 0 0 46px;
  place-items: center;
  border-radius: 12px;
  color: #1e6a58;
  background: #e7f2ee;
  font-family: var(--font-serif);
  font-size: 17px;
  font-weight: 700;
}

.rg-teal { color: #286f70; background: #e7f3f2; }
.rg-blue { color: #3b6490; background: #eaf1f8; }
.rg-amber { color: #9a651f; background: #fbf1df; }
.rg-red { color: #a6443a; background: #fbeae6; }

.rg-copy {
  display: flex;
  min-width: 0;
  flex: 1;
  flex-direction: column;
  gap: 4px;
}

.rg-copy strong {
  overflow: hidden;
  color: var(--text);
  font-size: 12px;
  font-weight: 600;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.rg-copy small {
  overflow: hidden;
  color: var(--muted);
  font-size: 10px;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.rg-arrow {
  flex: 0 0 auto;
  color: #a9b3ae;
  font-size: 13px;
}

.student-quote-card {
  position: relative;
  overflow: hidden;
  padding: 23px 23px 24px;
  border: 1px solid #e8dfce;
  border-radius: var(--radius);
  background: linear-gradient(145deg, #f9f3e7, #f5eee1);
}

.quote-eye {
  margin-bottom: 13px;
  color: #a48248;
  font-size: 10px;
  font-weight: 600;
  letter-spacing: 0.18em;
}

.student-quote-card p {
  margin: 0 0 12px;
  color: #4e503e;
  font-family: var(--font-serif);
  font-size: 17px;
  line-height: 1.85;
}

.student-quote-card small {
  color: #918b79;
  font-size: 11px;
  line-height: 1.6;
}

.quote-seal {
  position: absolute;
  right: 17px;
  bottom: 16px;
  display: grid;
  width: 37px;
  height: 37px;
  place-items: center;
  border: 1px solid rgba(168, 117, 66, 0.42);
  border-radius: 9px;
  color: rgba(161, 92, 56, 0.62);
  font-family: var(--font-serif);
  font-size: 19px;
  transform: rotate(-7deg);
}

@media (max-width: 1200px) {
  .stat-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .manager-grid,
  .teacher-layout,
  .student-grid {
    grid-template-columns: 1fr;
  }

  .teacher-side {
    display: grid;
    grid-template-columns: 1fr 1fr;
  }
}

@media (max-width: 700px) {
  .hero,
  .student-banner {
    align-items: flex-start;
    flex-direction: column;
    padding: 22px 21px;
  }

  .hero-seal {
    width: 100%;
    min-width: 0;
    height: auto;
    padding: 13px 15px;
    flex-direction: row;
    justify-content: space-between;
    transform: none;
  }

  .hero-seal strong {
    margin: 0;
    font-size: 20px;
  }

  .hero-seal small {
    display: none;
  }

  .teacher-seal strong {
    font-size: 24px;
  }

  .teacher-class-grid,
  .teacher-side {
    grid-template-columns: 1fr;
  }

  .teacher-class-grid {
    gap: 12px;
  }

  .activity-row {
    align-items: flex-start;
    flex-wrap: wrap;
    gap: 8px 10px;
  }

  .activity-time {
    width: auto;
    flex-basis: auto;
  }

  .activity-body {
    flex-basis: calc(100% - 32px);
    order: 4;
  }

  .activity-user {
    display: none;
  }

  .pending-row {
    flex-wrap: wrap;
  }

  .pending-main {
    flex-basis: calc(100% - 52px);
  }

  .pending-row .el-button {
    margin-left: 47px;
  }

  .gpa-orbit {
    align-self: center;
  }

  .stat-grid {
    gap: 11px;
  }

  .schedule-row {
    flex-wrap: wrap;
    gap: 9px 12px;
  }

  .schedule-info {
    flex-basis: calc(100% - 110px);
  }

  .schedule-row > .pill-soft {
    margin-left: 92px;
  }

  .student-grid {
    gap: 16px;
  }
}

@media (max-width: 420px) {
  .stat-grid {
    grid-template-columns: 1fr;
  }

  .quality-numbers {
    gap: 8px;
  }
}
</style>
