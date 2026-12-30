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
  Refresh,
  Tickets,
  Timer,
  TrendCharts,
  User,
} from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import PageHeader from '../zujian/YemianBiaoti.vue'
import StatCard from '../zujian/TongjiKapian.vue'
import StatusTag from '../zujian/ZhuangtaiBiaoqian.vue'
import { http, errorMessage } from '../jiekou/Qingqiu'
import { useAuthStore } from '../zhuangtai/DengluZhuangtai'
import type { DashboardData } from '../Leixing'
import { ACTION_LABELS, CATEGORY_LABELS, WEEKDAY_NAMES } from '../gongju/Changliang'
import { dateRange, formatShortDate, initialOf, percentText, scheduleText, scoreText } from '../gongju/Geshihua'

const router = useRouter()
const auth = useAuthStore()
const data = ref<DashboardData | null>(null)
const loading = ref(true)

const stats = computed(() => data.value?.stats || {})
const distribution = computed(() => data.value?.distribution || [])
const maxDist = computed(() => Math.max(1, ...distribution.value.map((item) => item.count)))
const distColors = ['#d46211', '#e28f45', '#eab87e', '#9ca8b6', '#cf5e51']
const pageSubtitle = computed(() => {
  const name = data.value?.currentSemester?.name
  if (!name) return '查看当前教学运行数据。'
  if (data.value?.role === 'TEACHER') return `当前学期：${name}。以下为本人教学班和成绩录入进度。`
  if (data.value?.role === 'STUDENT') return `当前学期：${name}。以下为本人学习情况和本学期课表。`
  return `当前学期：${name}。以下为学院教学运行数据概况。`
})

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

function teacherAction(status: string): string {
  if (status === 'DRAFT') return '录入成绩'
  if (status === 'SUBMITTED') return '查看进度'
  return '查看成绩'
}
</script>

<template>
  <div class="page dashboard-page">
    <div v-if="loading && !data" class="card card-pad">
      <el-skeleton :rows="7" animated />
    </div>

    <template v-else-if="data">
      <!-- 管理员 / 教务 -->
      <template v-if="data.role === 'ADMIN' || data.role === 'ACADEMIC'">
        <PageHeader title="工作台" :subtitle="pageSubtitle">
          <template #actions>
            <el-button v-if="data.role === 'ACADEMIC'" type="primary" :icon="EditPen" @click="go('/review')">成绩审核</el-button>
            <el-button v-else :icon="User" @click="go('/base/students')">学生档案</el-button>
            <el-button :icon="TrendCharts" @click="go('/analytics')">成绩分析</el-button>
          </template>
        </PageHeader>

        <div class="term-strip card">
          <div class="term-main">
            <span class="term-label">当前学期</span>
            <strong>{{ data.currentSemester?.name || '未设置' }}</strong>
            <span class="term-date">{{ data.currentSemester ? dateRange(data.currentSemester.startDate, data.currentSemester.endDate) : '' }}</span>
          </div>
          <div class="term-counts">
            <span>草稿 <b>{{ stats.draftCount || 0 }}</b></span>
            <span>待审核 <b>{{ stats.submittedCount || 0 }}</b></span>
            <span>已发布 <b>{{ stats.publishedCount || 0 }}</b></span>
            <span>本学期教学班 <b>{{ stats.currentOfferings || 0 }}</b></span>
          </div>
        </div>

        <div class="stat-grid">
          <StatCard label="在校学生" :value="stats.students || 0" :hint="`${stats.majors || 0} 个专业 · ${stats.classes || 0} 个行政班`" :icon="User" tone="blue" suffix="人" />
          <StatCard label="本学期教学班" :value="stats.currentOfferings || 0" :hint="`${stats.teachers || 0} 位教师 · ${stats.courses || 0} 门课程`" :icon="Collection" tone="blue" suffix="个" />
          <StatCard label="待审核成绩" :value="stats.pendingReview || 0" hint="已提交，等待教务审核发布" :icon="EditPen" tone="clay" suffix="个" />
          <StatCard label="已发布教学班" :value="stats.publishedCount || 0" hint="学生可在成绩单中查询" :icon="Checked" tone="gold" suffix="个" />
        </div>

        <div class="dashboard-columns">
          <section class="card card-pad">
            <div class="section-heading">
              <div>
                <h3>待审核成绩</h3>
                <p>按提交时间排序</p>
              </div>
              <el-button v-if="data.role === 'ACADEMIC'" link type="primary" @click="go('/review')">全部待审核</el-button>
            </div>
            <div v-if="data.pendingClasses?.length" class="pending-list">
              <div v-for="tc in data.pendingClasses" :key="tc.id" class="pending-row">
                <div class="pending-main">
                  <div class="cell-main">{{ tc.courseName }}</div>
                  <div class="cell-sub">{{ tc.className }} · {{ tc.teacherName }} · {{ formatShortDate(tc.submittedAt) }} 提交</div>
                </div>
                <span class="pill-soft">{{ tc.enteredCount }}/{{ tc.enrolledCount }} 人</span>
                <el-button v-if="data.role === 'ACADEMIC'" size="small" type="primary" plain @click="goSheet(tc.id)">审核</el-button>
                <el-button v-else size="small" @click="goSheet(tc.id)">查看</el-button>
              </div>
            </div>
            <div v-else class="empty-block small-empty">
              <p>当前没有待审核的教学班。</p>
            </div>
          </section>

          <section class="card card-pad">
            <div class="section-heading">
              <div>
                <h3>成绩概况</h3>
                <p>本学期已发布成绩统计</p>
              </div>
            </div>
            <div class="summary-pair">
              <div><span>平均分</span><strong>{{ scoreText(stats.averageScore) }}</strong></div>
              <div><span>及格率</span><strong>{{ percentText(stats.passRate) }}</strong></div>
            </div>
            <div class="dist-list">
              <div v-for="(item, index) in distribution" :key="item.label" class="dist-row">
                <span class="dist-label">{{ item.label }}</span>
                <div class="dist-track"><div class="dist-fill" :style="{ width: `${(item.count / maxDist) * 100}%`, background: distColors[index % distColors.length] }" /></div>
                <span class="dist-value">{{ item.count }} 人</span>
              </div>
            </div>
          </section>
        </div>

        <section class="card card-pad activity-panel">
          <div class="section-heading">
            <div>
              <h3>最近操作记录</h3>
              <p>来自登录认证、教学班和成绩管理等操作</p>
            </div>
            <el-button v-if="data.role === 'ADMIN'" link type="primary" @click="go('/system/logs')">查看全部</el-button>
          </div>
          <div v-if="data.recentLogs?.length" class="activity-list">
            <div v-for="log in data.recentLogs" :key="log.id" class="activity-row">
              <span class="activity-time">{{ formatShortDate(log.createdAt) }}</span>
              <div class="activity-body">
                <strong>{{ actionLabel(log.action) }}</strong>
                <span>{{ log.detail }}</span>
              </div>
              <span class="activity-user">{{ log.username || 'system' }}</span>
            </div>
          </div>
          <div v-else class="empty-block small-empty"><p>暂无操作记录。</p></div>
        </section>
      </template>

      <!-- 教师 -->
      <template v-else-if="data.role === 'TEACHER'">
        <PageHeader title="工作台" :subtitle="pageSubtitle">
          <template #actions>
            <el-button type="primary" :icon="Reading" @click="go('/my-classes')">我的教学班</el-button>
            <el-button :icon="TrendCharts" @click="go('/analytics')">成绩分析</el-button>
            <el-button :icon="Refresh" @click="load">刷新</el-button>
          </template>
        </PageHeader>

        <div class="term-strip card">
          <div class="term-main">
            <span class="term-label">当前学期</span>
            <strong>{{ data.currentSemester?.name || '-' }}</strong>
            <span class="term-date">{{ data.currentSemester ? dateRange(data.currentSemester.startDate, data.currentSemester.endDate) : '' }}</span>
          </div>
          <div class="term-counts">
            <span>教学班 <b>{{ stats.myClasses || 0 }}</b></span>
            <span>学生人次 <b>{{ stats.studentCount || 0 }}</b></span>
            <span>待录入 <b>{{ stats.pendingInput || 0 }}</b> 条</span>
          </div>
        </div>

        <div class="stat-grid">
          <StatCard label="我的教学班" :value="stats.myClasses || 0" hint="当前学期任教的教学班" :icon="Reading" tone="blue" suffix="个" />
          <StatCard label="待录入人次" :value="stats.pendingInput || 0" hint="草稿教学班中尚未完成的成绩记录" :icon="EditPen" tone="clay" suffix="条" />
          <StatCard label="待审核教学班" :value="stats.submittedCount || 0" hint="已提交，等待教务处审核" :icon="Timer" tone="gold" suffix="个" />
          <StatCard label="已发布教学班" :value="stats.publishedCount || 0" hint="已通过审核并面向学生发布" :icon="Checked" tone="blue" suffix="个" />
        </div>

        <div class="teacher-layout">
          <section>
            <div class="section-heading">
              <div>
                <h3>我的教学班</h3>
                <p>点击进入成绩录入或查看详情</p>
              </div>
              <el-button link type="primary" @click="go('/my-classes')">查看全部</el-button>
            </div>
            <div v-if="data.classes?.length" class="teacher-class-grid">
              <article v-for="tc in data.classes.slice(0, 6)" :key="tc.id" class="teacher-class-card card">
                <div class="tcc-top">
                  <StatusTag :status="tc.gradeStatus" />
                  <span class="pill-soft">{{ CATEGORY_LABELS[tc.courseCategory] || tc.courseCategory }}</span>
                </div>
                <h4>{{ tc.courseName }}</h4>
                <p class="tcc-class">{{ tc.className }} · {{ tc.majorName }}</p>
                <div class="tcc-meta">
                  <span>{{ scheduleText(tc) }}</span>
                  <span>{{ tc.weeks }} · {{ tc.credits }} 学分</span>
                </div>
                <div class="tcc-progress">
                  <div class="progress-copy"><span>录入进度</span><b>{{ tc.enteredCount }} / {{ tc.enrolledCount }}</b></div>
                  <div class="progress-track"><div class="progress-fill" :style="{ width: `${tc.enrolledCount ? (tc.enteredCount / tc.enrolledCount) * 100 : 0}%` }" /></div>
                </div>
                <div v-if="tc.reviewRemark && tc.gradeStatus === 'DRAFT'" class="tcc-remark">教务意见：{{ tc.reviewRemark }}</div>
                <div class="tcc-foot">
                  <span class="muted">共 {{ tc.enrolledCount }} 名学生</span>
                  <el-button :type="tc.gradeStatus === 'DRAFT' ? 'primary' : 'default'" size="small" @click="goSheet(tc.id)">
                    {{ teacherAction(tc.gradeStatus) }} <el-icon class="el-icon--right"><ArrowRight /></el-icon>
                  </el-button>
                </div>
              </article>
            </div>
            <div v-else class="card empty-block"><el-icon><Reading /></el-icon><p>本学期暂无教学班安排。</p></div>
          </section>

          <aside class="teacher-side">
            <section class="card card-pad">
              <div class="section-heading">
                <div><h3>本人成绩分布</h3><p>已发布教学班成绩统计</p></div>
              </div>
              <div class="summary-pair">
                <div><span>平均分</span><strong>{{ scoreText(stats.averageScore) }}</strong></div>
                <div><span>及格率</span><strong>{{ percentText(stats.passRate) }}</strong></div>
              </div>
              <div class="dist-list">
                <div v-for="(item, index) in distribution" :key="item.label" class="dist-row">
                  <span class="dist-label">{{ item.label }}</span>
                  <div class="dist-track"><div class="dist-fill" :style="{ width: `${(item.count / maxDist) * 100}%`, background: distColors[index % distColors.length] }" /></div>
                  <span class="dist-value">{{ item.count }}</span>
                </div>
              </div>
            </section>
            <section class="card card-pad">
              <div class="section-heading"><div><h3>最近操作</h3><p>本人成绩相关记录</p></div></div>
              <div v-if="data.recentLogs?.length" class="mini-activity">
                <div v-for="log in data.recentLogs.slice(0, 5)" :key="log.id" class="mini-activity-row">
                  <div><strong>{{ actionLabel(log.action) }}</strong><p>{{ log.detail }}</p><small>{{ formatShortDate(log.createdAt) }}</small></div>
                </div>
              </div>
              <div v-else class="empty-block small-empty"><p>暂无操作记录。</p></div>
            </section>
          </aside>
        </div>
      </template>

      <!-- 学生 -->
      <template v-else-if="data.role === 'STUDENT'">
        <PageHeader title="工作台" :subtitle="pageSubtitle">
          <template #actions>
            <el-button :icon="Calendar" @click="go('/schedule')">我的课表</el-button>
            <el-button type="primary" :icon="Tickets" @click="go('/my-grades')">查看我的成绩</el-button>
          </template>
        </PageHeader>

        <section class="student-top card">
          <div class="student-who">
            <span class="student-avatar">{{ initialOf(data.studentInfo?.studentName) }}</span>
            <div>
              <h2>{{ data.studentInfo?.studentName || auth.profile?.displayName }} 同学</h2>
              <p>{{ data.studentInfo?.majorName }} · {{ data.studentInfo?.className }} · 学号 {{ data.studentInfo?.studentNo }}</p>
            </div>
          </div>
          <div class="student-term">
            <span>当前学期</span>
            <strong>{{ data.currentSemester?.name || '-' }}</strong>
            <small>本学期 {{ stats.currentCourseCount || 0 }} 门课程，已公布 {{ stats.publishedCurrentCount || 0 }} 门</small>
          </div>
        </section>

        <div class="stat-grid">
          <StatCard label="平均绩点" :value="Number(stats.gpa || 0).toFixed(2)" hint="已发布课程按学分加权" :icon="Medal" tone="blue" />
          <StatCard label="加权平均分" :value="scoreText(stats.averageScore)" hint="已发布课程按学分加权" :icon="TrendCharts" tone="blue" suffix="分" />
          <StatCard label="已获学分" :value="scoreText(stats.earnedCredits)" :hint="`已修读 ${scoreText(stats.attemptedCredits)} 学分`" :icon="Reading" tone="gold" suffix="学分" />
          <StatCard label="不及格课程" :value="stats.failedCourses || 0" :hint="`已修读 ${stats.courseCount || 0} 门课程`" :icon="Tickets" tone="clay" suffix="门" />
        </div>

        <div class="student-grid">
          <section>
            <div v-if="data.warnings?.length" class="notice-box warning-box">
              <strong>学业提醒</strong>
              <p v-for="(warning, index) in data.warnings" :key="index">{{ warning }}</p>
            </div>
            <div v-else-if="(stats.courseCount || 0) > 0" class="notice-box ok-box">
              <strong>学业状态正常</strong>
              <p>目前已发布的课程均已达到及格线。</p>
            </div>

            <div class="section-heading subject-heading">
              <div><h3>本学期课表</h3><p>来自本行政班本学期教学班安排</p></div>
              <el-button link type="primary" @click="go('/schedule')">完整课表</el-button>
            </div>
            <div v-if="data.schedule?.length" class="schedule-list">
              <div v-for="tc in data.schedule" :key="tc.id" class="schedule-row card">
                <div class="schedule-day">
                  <strong>{{ WEEKDAY_NAMES[tc.weekday] }}</strong>
                  <span>第 {{ tc.startSection }}-{{ tc.endSection }} 节</span>
                </div>
                <div class="schedule-info">
                  <div class="schedule-title"><strong>{{ tc.courseName }}</strong><StatusTag :status="tc.gradeStatus" /></div>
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
                <div><h3>最新成绩</h3><p>仅显示已审核发布的课程</p></div>
                <el-button link type="primary" @click="go('/my-grades')">查看全部</el-button>
              </div>
              <div v-if="data.recentGrades?.length" class="recent-grade-list">
                <button v-for="grade in data.recentGrades" :key="grade.id" class="recent-grade" type="button" @click="go('/my-grades')">
                  <span class="rg-score">{{ scoreText(grade.totalScore) }}</span>
                  <span class="rg-copy">
                    <strong>{{ grade.courseName }}</strong>
                    <small>{{ grade.semesterName }} · {{ grade.credits }} 学分 · {{ grade.letterGrade }}</small>
                  </span>
                  <el-icon class="rg-arrow"><ArrowRight /></el-icon>
                </button>
              </div>
              <div v-else class="empty-block small-empty"><p>暂无已发布成绩。</p></div>
            </section>
            <section class="card card-pad grade-note">
              <div class="section-heading"><div><h3>成绩说明</h3></div></div>
              <p>1. 本页仅统计已通过教务审核并发布的课程成绩。</p>
              <p>2. 平均绩点与加权平均分按课程学分加权计算。</p>
              <p>3. 如对成绩有疑问，请向任课教师或学院教务办公室咨询。</p>
            </section>
          </aside>
        </div>
      </template>
    </template>
  </div>
</template>

<style scoped>
.term-strip {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  margin-bottom: 16px;
  padding: 13px 18px;
  background: #fff;
}
.term-main { display: flex; align-items: center; flex-wrap: wrap; gap: 9px; min-width: 0; }
.term-label { padding: 2px 7px; border-radius: 4px; color: #d46211; background: #fcefe1; font-size: 12px; }
.term-main strong { color: #1f2937; font-size: 15px; font-weight: 600; }
.term-date { color: #8a94a6; font-size: 12px; }
.term-counts { display: flex; flex-wrap: wrap; justify-content: flex-end; gap: 6px 18px; color: #647084; font-size: 12.5px; }
.term-counts b { color: #1f2937; font-size: 15px; font-weight: 600; margin: 0 2px; }
.stat-grid { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 14px; margin-bottom: 16px; }
.dashboard-columns { display: grid; grid-template-columns: minmax(0, 1.35fr) minmax(300px, 0.85fr); gap: 16px; margin-bottom: 16px; align-items: start; }
.pending-list { display: flex; flex-direction: column; }
.pending-row { display: flex; align-items: center; gap: 12px; padding: 12px 0; border-bottom: 1px solid #eef0f4; }
.pending-row:last-child { border-bottom: none; padding-bottom: 2px; }
.pending-main { flex: 1; min-width: 0; }
.pending-row .el-button { flex: 0 0 auto; }
.summary-pair { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; margin-bottom: 16px; }
.summary-pair > div { padding: 12px 13px; border: 1px solid #e9edf3; border-radius: 6px; background: #fafbfd; }
.summary-pair span { display: block; color: #7c8799; font-size: 12px; }
.summary-pair strong { display: block; margin-top: 5px; color: #1f2937; font-size: 23px; font-weight: 600; }
.dist-list { display: flex; flex-direction: column; gap: 11px; }
.dist-row { display: grid; grid-template-columns: 46px minmax(0, 1fr) 46px; align-items: center; gap: 9px; }
.dist-label { color: #4b5563; font-size: 12.5px; }
.dist-track { height: 8px; overflow: hidden; border-radius: 4px; background: #eef1f5; }
.dist-fill { height: 100%; border-radius: 4px; }
.dist-value { color: #4b5563; font-size: 12px; text-align: right; white-space: nowrap; }
.activity-panel { margin-bottom: 0; }
.activity-list { display: flex; flex-direction: column; }
.activity-row { display: flex; align-items: center; gap: 14px; padding: 10px 0; border-bottom: 1px solid #eef0f4; font-size: 12.5px; }
.activity-row:last-child { border-bottom: none; padding-bottom: 1px; }
.activity-time { width: 82px; flex: 0 0 82px; color: #8a94a6; font-size: 12px; }
.activity-body { flex: 1; min-width: 0; display: flex; align-items: center; gap: 10px; }
.activity-body strong { flex: 0 0 auto; color: #374151; font-weight: 500; }
.activity-body span { overflow: hidden; color: #7c8799; white-space: nowrap; text-overflow: ellipsis; }
.activity-user { flex: 0 0 86px; color: #9aa4b4; font-size: 12px; text-align: right; }
.small-empty { padding: 20px 10px; }
.small-empty p { margin: 0; color: #8a94a6; font-size: 12.5px; }
/* 教师 */
.teacher-layout { display: grid; grid-template-columns: minmax(0, 1.45fr) minmax(290px, 0.75fr); gap: 18px; align-items: start; }
.teacher-class-grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 13px; }
.teacher-class-card { display: flex; flex-direction: column; min-height: 268px; padding: 17px 17px 14px; }
.tcc-top { display: flex; align-items: center; justify-content: space-between; gap: 8px; }
.teacher-class-card h4 { margin: 14px 0 4px; color: #1f2937; font-size: 16px; font-weight: 600; line-height: 1.45; }
.tcc-class { margin: 0 0 11px; color: #647084; font-size: 12px; }
.tcc-meta { display: flex; flex-direction: column; gap: 4px; color: #8a94a6; font-size: 12px; line-height: 1.55; }
.tcc-progress { margin-top: auto; padding-top: 14px; }
.progress-copy { display: flex; justify-content: space-between; margin-bottom: 6px; color: #7c8799; font-size: 12px; }
.progress-copy b { color: #4b5563; font-weight: 500; }
.progress-track { height: 6px; overflow: hidden; border-radius: 3px; background: #edf0f4; }
.progress-fill { height: 100%; border-radius: 3px; background: #d46211; }
.tcc-remark { margin-top: 9px; padding: 7px 9px; border-radius: 4px; color: #855d22; background: #fff7e6; font-size: 11px; line-height: 1.5; }
.tcc-foot { display: flex; align-items: center; justify-content: space-between; gap: 8px; margin-top: 11px; color: #8a94a6; font-size: 12px; }
.teacher-side { display: flex; flex-direction: column; gap: 14px; }
.mini-activity-row { padding: 9px 0; border-bottom: 1px solid #eef0f4; }
.mini-activity-row:last-child { border-bottom: none; padding-bottom: 0; }
.mini-activity-row strong { display: block; color: #374151; font-size: 12.5px; font-weight: 500; }
.mini-activity-row p { margin: 3px 0; color: #7c8799; font-size: 12px; line-height: 1.55; }
.mini-activity-row small { color: #9aa4b4; font-size: 11px; }
/* 学生 */
.student-top { display: flex; align-items: center; justify-content: space-between; gap: 16px; margin-bottom: 16px; padding: 16px 20px; }
.student-who { display: flex; align-items: center; gap: 12px; min-width: 0; }
.student-avatar { display: grid; width: 42px; height: 42px; flex: 0 0 42px; place-items: center; border-radius: 8px; color: #fff; background: #d46211; font-size: 20px; font-weight: 600; }
.student-who h2 { margin: 0 0 4px; color: #1f2937; font-size: 18px; font-weight: 600; }
.student-who p { margin: 0; color: #7c8799; font-size: 12.5px; }
.student-term { text-align: right; }
.student-term span { display: block; color: #8a94a6; font-size: 11px; }
.student-term strong { display: block; margin: 3px 0; color: #374151; font-size: 13px; font-weight: 500; }
.student-term small { display: block; color: #7c8799; font-size: 12px; }
.student-grid { display: grid; grid-template-columns: minmax(0, 1.3fr) minmax(290px, 0.8fr); gap: 16px; align-items: start; }
.notice-box { margin-bottom: 16px; padding: 12px 14px; border-radius: 6px; border: 1px solid #f1dcc0; color: #855d22; background: #fff9ee; font-size: 12.5px; line-height: 1.65; }
.notice-box strong { display: block; margin-bottom: 3px; font-weight: 600; }
.notice-box p { margin: 2px 0; }
.ok-box { border-color: #d5e8dd; color: #2c6b55; background: #f2f9f5; }
.subject-heading { margin-top: 2px; }
.schedule-list { display: flex; flex-direction: column; gap: 9px; }
.schedule-row { display: flex; align-items: center; gap: 14px; padding: 12px 15px; }
.schedule-day { width: 76px; flex: 0 0 76px; }
.schedule-day strong { display: block; color: #1f2937; font-size: 14px; font-weight: 600; }
.schedule-day span { display: block; margin-top: 4px; color: #8a94a6; font-size: 11px; }
.schedule-info { flex: 1; min-width: 0; }
.schedule-title { display: flex; align-items: center; flex-wrap: wrap; gap: 7px; }
.schedule-title strong { color: #374151; font-size: 13.5px; font-weight: 500; }
.schedule-info p { margin: 5px 0 0; color: #8a94a6; font-size: 12px; }
.student-side { display: flex; flex-direction: column; gap: 14px; }
.recent-grade-list { display: flex; flex-direction: column; }
.recent-grade { display: flex; width: 100%; align-items: center; gap: 10px; padding: 10px 0; border: none; border-bottom: 1px solid #eef0f4; text-align: left; background: transparent; cursor: pointer; }
.recent-grade:last-child { border-bottom: none; padding-bottom: 2px; }
.rg-score { display: grid; width: 42px; height: 40px; flex: 0 0 42px; place-items: center; border-radius: 6px; color: #d46211; background: #fcefe1; font-size: 15px; font-weight: 600; }
.rg-copy { display: flex; min-width: 0; flex: 1; flex-direction: column; gap: 3px; }
.rg-copy strong { overflow: hidden; color: #374151; font-size: 12.5px; font-weight: 500; text-overflow: ellipsis; white-space: nowrap; }
.rg-copy small { overflow: hidden; color: #8a94a6; font-size: 11px; text-overflow: ellipsis; white-space: nowrap; }
.rg-arrow { color: #a6afbd; font-size: 13px; }
.grade-note p { margin: 0 0 6px; color: #647084; font-size: 12px; line-height: 1.7; }
.grade-note p:last-child { margin-bottom: 0; }
@media (max-width: 1180px) {
  .stat-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .dashboard-columns, .teacher-layout, .student-grid { grid-template-columns: 1fr; }
  .teacher-side { display: grid; grid-template-columns: 1fr 1fr; }
}
@media (max-width: 700px) {
  .term-strip, .student-top { align-items: flex-start; flex-direction: column; }
  .term-counts { justify-content: flex-start; }
  .student-term { text-align: left; }
  .teacher-class-grid, .teacher-side { grid-template-columns: 1fr; }
  .activity-row { flex-wrap: wrap; gap: 5px 10px; }
  .activity-time { width: auto; flex-basis: auto; }
  .activity-body { flex-basis: 100%; align-items: flex-start; flex-direction: column; gap: 2px; }
  .activity-user { display: none; }
  .schedule-row { flex-wrap: wrap; gap: 8px 12px; }
  .schedule-info { flex-basis: calc(100% - 92px); }
  .schedule-row > .pill-soft { margin-left: 90px; }
  .student-who h2 { font-size: 17px; }
}
@media (max-width: 420px) {
  .stat-grid { grid-template-columns: 1fr; }
  .summary-pair { gap: 8px; }
}
</style>
