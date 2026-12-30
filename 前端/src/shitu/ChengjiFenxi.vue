<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { CircleCheck, Medal, Refresh, TrendCharts, Warning } from '@element-plus/icons-vue'
import PageHeader from '../zujian/YemianBiaoti.vue'
import StatCard from '../zujian/TongjiKapian.vue'
import TrendChart from '../zujian/ChengjiQushiTu.vue'
import { http, errorMessage } from '../jiekou/Qingqiu'
import { useAuthStore } from '../zhuangtai/DengluZhuangtai'
import type { Analytics, Semester } from '../Leixing'
import { percentText, scoreText } from '../gongju/Geshihua'

const auth = useAuthStore()
const loading = ref(true)
const semesters = ref<Semester[]>([])
const selectedSemesterId = ref<number | undefined>(undefined)
const data = ref<Analytics | null>(null)
const showAllCourses = ref(false)
const distColors = ['#d46211', '#e28f45', '#eab87e', '#9ca8b6', '#cf5e51']

const isTeacher = computed(() => auth.profile?.role === 'TEACHER')
const subtitle = computed(() => (isTeacher.value
  ? '仅统计本人任教教学班中已发布的成绩，按学期查看平均分、及格率与学业预警。'
  : '基于教务审核通过并已发布的成绩记录，为课程建设、班级学情与学业帮扶提供数据依据。'))
const distributionTotal = computed(() => (data.value?.distribution || []).reduce((sum, item) => sum + item.count, 0))
const maxDistribution = computed(() => Math.max(1, ...(data.value?.distribution || []).map((item) => item.count)))
const visibleCourses = computed(() => {
  const list = data.value?.courseStats || []
  return showAllCourses.value ? list : list.slice(0, 8)
})
const topClasses = computed(() => (data.value?.classStats || []).slice(0, 9))

onMounted(init)

async function init() {
  try {
    semesters.value = await http.get<Semester[]>('/semesters')
    selectedSemesterId.value = semesters.value.find((semester) => semester.current)?.id || semesters.value[0]?.id
    await load()
  } catch (error) {
    ElMessage.error(errorMessage(error))
  }
}

async function load() {
  loading.value = true
  try {
    data.value = await http.get<Analytics>('/analytics/overview', { semesterId: selectedSemesterId.value })
    showAllCourses.value = false
  } catch (error) {
    ElMessage.error(errorMessage(error))
  } finally {
    loading.value = false
  }
}

function handleSemesterChange() {
  load()
}
</script>

<template>
  <div class="page analytics-page">
    <PageHeader eyebrow="ACADEMIC INSIGHTS" title="成绩分析" :subtitle="subtitle">
      <template #actions>
        <el-select v-model="selectedSemesterId" placeholder="选择学期" style="width: 235px" @change="handleSemesterChange">
          <el-option v-for="semester in semesters" :key="semester.id" :label="`${semester.name}${semester.current ? ' · 当前' : ''}`" :value="semester.id" />
        </el-select>
        <el-button round :icon="Refresh" :loading="loading" @click="load">刷新数据</el-button>
      </template>
    </PageHeader>

    <div v-if="loading && !data" class="card card-pad"><el-skeleton :rows="10" animated /></div>

    <template v-else-if="data">
      <div v-if="isTeacher" class="scope-note">
        <el-icon><TrendCharts /></el-icon>
        <span>数据范围：仅包含你任教的教学班，且只统计已通过教务审核并发布成绩。</span>
      </div>

      <div class="analytics-caption">
        <span class="caption-term">{{ data.semesterName }}</span>
        <span>已发布 {{ data.publishedClassCount }} 个教学班 · {{ data.gradedCount }} 条有效成绩</span>
      </div>

      <div class="stat-grid">
        <StatCard label="有效成绩" :value="data.gradedCount" hint="来自已发布教学班的完整总评" :icon="CircleCheck" tone="blue" suffix="条" />
        <StatCard label="平均分" :value="scoreText(data.averageScore)" hint="所有有效总评的算术平均值" :icon="TrendCharts" tone="jade" suffix="分" />
        <StatCard label="及格率" :value="percentText(data.passRate)" hint="总评达到 60 分及以上的比例" :icon="Medal" tone="gold" />
        <StatCard label="优秀率" :value="percentText(data.excellentRate)" :hint="`不及格 ${data.failedCount} 人次，需重点帮扶`" :icon="Warning" tone="clay" />
      </div>

      <div class="analytics-main-grid">
        <section class="card card-pad distribution-card">
          <div class="section-heading">
            <div>
              <h3>成绩等级分布</h3>
              <p>按五级制统计：优秀 ≥90 · 良好 80–89 · 中等 70–79 · 及格 60–69</p>
            </div>
          </div>
          <div v-if="data.distribution.length" class="dist-list">
            <div v-for="(item, index) in data.distribution" :key="item.label" class="dist-row">
              <span class="dist-label"><i :style="{ background: distColors[index % distColors.length] }" />{{ item.label }}</span>
              <div class="dist-track">
                <div class="dist-fill" :style="{ width: `${(item.count / maxDistribution) * 100}%`, background: distColors[index % distColors.length] }" />
              </div>
              <span class="dist-value">{{ item.count }}<small> 人 · {{ Number(item.ratio).toFixed(1) }}%</small></span>
            </div>
          </div>
          <div class="dist-total">
            <span>合计</span>
            <strong>{{ distributionTotal }} <small>条成绩</small></strong>
          </div>
          <div class="distribution-footnote">
            <span class="footnote-dot" />
            等级与绩点按五级制换算，优秀 4.0、良好 3.0、中等 2.0、及格 1.0、不及格 0。
          </div>
        </section>

        <section class="card card-pad trend-card">
          <div class="section-heading">
            <div>
              <h3>多学期成绩趋势</h3>
              <p>按学期先后观察平均分与及格率变化，辅助判断教学质量走势</p>
            </div>
          </div>
          <TrendChart :items="data.trend" />
        </section>
      </div>

      <div class="analytics-lower-grid">
        <section class="card overview-table-card">
          <div class="overview-card-head">
            <div>
              <h3>教学班成绩明细</h3>
              <p>按平均分从高到低排列，共 {{ data.courseStats.length }} 个已发布教学班</p>
            </div>
            <el-button v-if="data.courseStats.length > 8" text type="primary" @click="showAllCourses = !showAllCourses">
              {{ showAllCourses ? '收起，仅看前 8 个' : `展开全部 ${data.courseStats.length} 个` }}
            </el-button>
          </div>
          <div v-if="data.courseStats.length" class="table-wrap">
            <el-table :data="visibleCourses" style="width: 100%">
              <el-table-column label="课程 / 教学班" min-width="210">
                <template #default="{ row }">
                  <div class="cell-main">{{ row.courseName }}</div>
                  <div class="cell-sub">{{ row.className }} · {{ row.teacherName }}老师</div>
                </template>
              </el-table-column>
              <el-table-column label="平均分" width="92" align="center">
                <template #default="{ row }"><strong class="avg-cell">{{ scoreText(row.averageScore) }}</strong></template>
              </el-table-column>
              <el-table-column label="最高 / 最低" min-width="116" align="center">
                <template #default="{ row }"><span class="range-cell">{{ scoreText(row.highestScore) }} <i>/</i> {{ scoreText(row.lowestScore) }}</span></template>
              </el-table-column>
              <el-table-column label="及格率" width="95" align="center">
                <template #default="{ row }"><span class="rate-cell" :class="{ low: Number(row.passRate) < 85 }">{{ Number(row.passRate).toFixed(1) }}%</span></template>
              </el-table-column>
              <el-table-column label="优秀率" width="90" align="center">
                <template #default="{ row }">{{ Number(row.excellentRate).toFixed(1) }}%</template>
              </el-table-column>
              <el-table-column label="成绩数" width="78" align="center" prop="count" />
            </el-table>
          </div>
          <div v-else class="empty-block"><p>当前学期暂无已发布的教学班成绩</p></div>
        </section>

        <aside class="card card-pad ranking-card">
          <div class="section-heading">
            <div>
              <h3>班级学情排行</h3>
              <p>按已发布课程的平均分排序</p>
            </div>
          </div>
          <div v-if="topClasses.length" class="ranking-list">
            <div v-for="(item, index) in topClasses" :key="item.classId" class="ranking-row">
              <span class="rank-badge" :class="[`rank-${index + 1}`, { 'rank-top': index < 3 }]">{{ index + 1 }}</span>
              <div class="ranking-info">
                <strong>{{ item.className }}</strong>
                <small>{{ item.majorName }} · {{ item.count }} 条成绩</small>
              </div>
              <div class="ranking-score">
                <strong>{{ scoreText(item.averageScore) }}</strong>
                <small>及格率 {{ percentText(item.passRate) }}</small>
              </div>
            </div>
          </div>
          <div v-else class="empty-block"><p>暂无班级统计数据</p></div>
        </aside>
      </div>

      <section class="card at-risk-card">
        <div class="overview-card-head">
          <div>
            <h3>学业预警名单</h3>
            <p>本学期已发布成绩中存在不及格课程的学生（按不及格门数降序，最多展示 20 人）</p>
          </div>
          <span class="at-risk-badge">{{ data.atRiskStudents.length }} 人</span>
        </div>
        <div v-if="data.atRiskStudents.length" class="table-wrap">
          <el-table :data="data.atRiskStudents" style="width: 100%">
            <el-table-column label="学生" min-width="130">
              <template #default="{ row }">
                <div class="cell-main">{{ row.studentName }}</div>
                <div class="cell-sub mono">{{ row.studentNo }}</div>
              </template>
            </el-table-column>
            <el-table-column label="班级" min-width="185">
              <template #default="{ row }">
                <div class="cell-main">{{ row.className }}</div>
                <div class="cell-sub">{{ row.majorName }}</div>
              </template>
            </el-table-column>
            <el-table-column label="不及格门数" width="110" align="center">
              <template #default="{ row }"><span class="fail-count">{{ row.failedCourses }} 门</span></template>
            </el-table-column>
            <el-table-column label="学期绩点" width="100" align="center">
              <template #default="{ row }">{{ Number(row.gpa).toFixed(2) }}</template>
            </el-table-column>
            <el-table-column label="加权平均分" width="112" align="center">
              <template #default="{ row }">{{ scoreText(row.averageScore) }}</template>
            </el-table-column>
            <el-table-column label="建议" min-width="200">
              <template #default="{ row }">
                <span class="advice-text">{{ row.failedCourses >= 2 ? '建议优先约谈，安排学业帮扶' : '关注补考通知，跟进复习情况' }}</span>
              </template>
            </el-table-column>
          </el-table>
        </div>
        <div v-else class="empty-block positive-empty">
          <el-icon><CircleCheck /></el-icon>
          <p>本学期已发布成绩中没有不及格课程，学业状态整体良好。</p>
        </div>
      </section>
    </template>
  </div>
</template>

<style scoped>
.scope-note {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 14px;
  padding: 10px 14px;
  border: 1px solid #d7e7e2;
  border-radius: 11px;
  color: #356357;
  background: #eff7f4;
  font-size: 12px;
  line-height: 1.6;
}

.analytics-caption {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 14px;
  color: var(--muted);
  font-size: 12px;
}

.caption-term {
  padding: 5px 11px;
  border-radius: 7px;
  color: #fff;
  background: var(--ink);
  font-size: 12px;
}

.stat-grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 16px;
  margin-bottom: 18px;
}

.analytics-main-grid {
  display: grid;
  grid-template-columns: minmax(300px, 0.72fr) minmax(0, 1.28fr);
  gap: 18px;
  margin-bottom: 18px;
}

.distribution-card {
  display: flex;
  flex-direction: column;
}

.dist-list {
  display: flex;
  flex: 1;
  flex-direction: column;
  justify-content: center;
  gap: 17px;
  padding: 6px 0 17px;
}

.dist-row {
  display: grid;
  grid-template-columns: 66px minmax(0, 1fr) 106px;
  align-items: center;
  gap: 10px;
}

.dist-label {
  display: flex;
  align-items: center;
  gap: 7px;
  color: var(--text-2);
  font-size: 12px;
}

.dist-label i {
  width: 7px;
  height: 7px;
  border-radius: 2px;
}

.dist-track {
  height: 10px;
  overflow: hidden;
  border-radius: 9px;
  background: #f1eee6;
}

.dist-fill {
  height: 100%;
  border-radius: inherit;
  transition: width 0.6s ease;
}

.dist-value {
  color: var(--ink);
  font-family: var(--font-serif);
  font-size: 16px;
  font-weight: 700;
  text-align: right;
  white-space: nowrap;
}

.dist-value small {
  color: var(--muted);
  font-family: var(--font-sans);
  font-size: 10px;
  font-weight: 400;
}

.dist-total {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-top: auto;
  padding-top: 14px;
  border-top: 1px solid #f0ece3;
  color: var(--muted);
  font-size: 12px;
}

.dist-total strong {
  color: var(--ink);
  font-family: var(--font-serif);
  font-size: 24px;
  font-weight: 700;
}

.dist-total strong small {
  color: var(--muted);
  font-family: var(--font-sans);
  font-size: 11px;
  font-weight: 400;
}

.distribution-footnote {
  display: flex;
  align-items: flex-start;
  gap: 7px;
  margin-top: 13px;
  color: var(--muted);
  font-size: 10px;
  line-height: 1.65;
}

.footnote-dot {
  width: 5px;
  height: 5px;
  flex: 0 0 5px;
  margin-top: 4px;
  border-radius: 50%;
  background: var(--gold);
}

.trend-card {
  min-width: 0;
}

.analytics-lower-grid {
  display: grid;
  grid-template-columns: minmax(0, 1.46fr) minmax(280px, 0.65fr);
  gap: 18px;
  margin-bottom: 18px;
  align-items: start;
}

.overview-table-card,
.at-risk-card {
  overflow: hidden;
}

.overview-card-head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 15px;
  padding: 21px 22px 16px;
}

.overview-card-head h3 {
  margin: 0;
  color: var(--ink);
  font-family: var(--font-serif);
  font-size: 19px;
  font-weight: 700;
}

.overview-card-head p {
  margin: 5px 0 0;
  color: var(--muted);
  font-size: 11px;
  line-height: 1.6;
}

.avg-cell {
  color: var(--ink);
  font-family: var(--font-serif);
  font-size: 17px;
}

.range-cell {
  color: var(--text-2);
  font-size: 12px;
}

.range-cell i {
  color: #bbc3be;
  font-style: normal;
}

.rate-cell {
  color: #256b57;
  font-size: 13px;
  font-weight: 600;
}

.rate-cell.low {
  color: #a5632d;
}

.ranking-card {
  min-height: 100%;
}

.ranking-list {
  display: flex;
  flex-direction: column;
}

.ranking-row {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 11px 0;
  border-bottom: 1px solid #f1ede5;
}

.ranking-row:last-child {
  border-bottom: none;
  padding-bottom: 2px;
}

.rank-badge {
  display: grid;
  width: 26px;
  height: 26px;
  flex: 0 0 26px;
  place-items: center;
  border-radius: 8px;
  color: #7c8983;
  background: #f0eee8;
  font-family: var(--font-serif);
  font-size: 13px;
  font-weight: 700;
}

.rank-badge.rank-top {
  color: #7c5b23;
  background: #f7efdc;
}

.rank-badge.rank-1 {
  color: #fff;
  background: var(--jade);
}

.ranking-info {
  min-width: 0;
  flex: 1;
}

.ranking-info strong {
  display: block;
  overflow: hidden;
  color: var(--text);
  font-size: 12px;
  font-weight: 600;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.ranking-info small {
  display: block;
  overflow: hidden;
  margin-top: 3px;
  color: var(--muted);
  font-size: 10px;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.ranking-score {
  flex: 0 0 auto;
  text-align: right;
}

.ranking-score strong {
  display: block;
  color: var(--ink);
  font-family: var(--font-serif);
  font-size: 17px;
}

.ranking-score small {
  display: block;
  margin-top: 2px;
  color: var(--muted);
  font-size: 9px;
}

.at-risk-badge {
  padding: 4px 11px;
  border-radius: 99px;
  color: #8c5c25;
  background: #fbf1df;
  font-size: 11px;
  white-space: nowrap;
}

.fail-count {
  padding: 3px 9px;
  border-radius: 7px;
  color: #a0453b;
  background: #fbece8;
  font-size: 12px;
  font-weight: 600;
}

.advice-text {
  color: var(--text-2);
  font-size: 12px;
}

.positive-empty .el-icon {
  color: #4b9a82;
}

@media (max-width: 1200px) {
  .stat-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .analytics-main-grid,
  .analytics-lower-grid {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 640px) {
  .stat-grid {
    gap: 11px;
  }

  .analytics-caption {
    align-items: flex-start;
    flex-direction: column;
    gap: 7px;
  }

  .dist-row {
    grid-template-columns: 55px minmax(0, 1fr) 94px;
    gap: 6px;
  }

  .overview-card-head {
    flex-direction: column;
    padding: 17px 15px 13px;
  }
}

@media (max-width: 420px) {
  .stat-grid {
    grid-template-columns: 1fr;
  }
}
</style>
