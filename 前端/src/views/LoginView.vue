<script setup lang="ts">
import { nextTick, reactive, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage, type FormInstance, type FormRules } from 'element-plus'
import { ArrowRight, Lock, Reading, School, Setting, User } from '@element-plus/icons-vue'
import { useAuthStore } from '../stores/auth'
import { errorMessage } from '../api/http'

const route = useRoute()
const router = useRouter()
const auth = useAuthStore()
const formRef = ref<FormInstance>()
const loading = ref(false)
const remembered = localStorage.getItem('zhixing_remember') || ''
const form = reactive({
  username: remembered,
  password: '',
})
const remember = ref(Boolean(remembered))

const rules: FormRules = {
  username: [{ required: true, message: '请输入登录账号', trigger: 'blur' }],
  password: [{ required: true, message: '请输入登录密码', trigger: 'blur' }],
}

const demos = [
  { role: '系统管理员', caption: '基础数据与系统治理', username: 'admin', password: 'Admin@123', icon: Setting, tone: 'jade' },
  { role: '教务人员', caption: '成绩审核与分析', username: 'jwc', password: 'Jwc@123', icon: School, tone: 'clay' },
  { role: '授课教师', caption: '成绩录入与提交', username: 'T2005', password: 'Teacher@123', icon: Reading, tone: 'blue' },
  { role: '学生', caption: '成绩查询与课表', username: '2025010101', password: 'Student@123', icon: User, tone: 'gold' },
]

function fillDemo(demo: typeof demos[number]) {
  form.username = demo.username
  form.password = demo.password
  nextTick(() => formRef.value?.clearValidate())
}

async function submit() {
  if (!formRef.value) return
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return
  loading.value = true
  try {
    await auth.login(form.username.trim(), form.password)
    if (remember.value) {
      localStorage.setItem('zhixing_remember', form.username.trim())
    } else {
      localStorage.removeItem('zhixing_remember')
    }
    const redirect = typeof route.query.redirect === 'string' && route.query.redirect.startsWith('/')
      ? route.query.redirect
      : '/dashboard'
    await router.replace(redirect)
  } catch (error) {
    ElMessage.error(errorMessage(error))
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <div class="login-page">
    <section class="login-story">
      <div class="story-grid" aria-hidden="true" />
      <div class="story-orbit orbit-one" aria-hidden="true" />
      <div class="story-orbit orbit-two" aria-hidden="true" />
      <div class="watermark-glyph" aria-hidden="true">绩</div>

      <div class="story-top">
        <div class="brand">
          <span class="brand-mark">知</span>
          <span class="brand-text">
            <strong>知行成绩</strong>
            <span>ZHIXING GRADEBOOK</span>
          </span>
        </div>
        <span class="term-chip">2026 — 2027 学年 · 第一学期</span>
      </div>

      <div class="story-main">
        <div class="eyebrow light">ACADEMIC RECORDS, REIMAGINED</div>
        <h1>让每一份成绩，<br /><em>有据可循。</em></h1>
        <p>
          面向高校教学场景的成绩管理平台。从一纸试卷到一份成长档案，
          把录入、审核、发布与学业分析，连成一条清晰可靠的链路。
        </p>
        <div class="story-facts">
          <div><strong>4</strong><span>覆盖专业</span></div>
          <div><strong>12</strong><span>行政班级</span></div>
          <div><strong>1,344</strong><span>成绩记录</span></div>
          <div><strong>3</strong><span>教学学期</span></div>
        </div>
      </div>

      <div class="story-bottom">
        <span class="quote-mark">“</span>
        <p>教育不是注满一桶水，而是点燃一把火。<br />而好的教务系统，让这把火被认真记录。</p>
        <small>江西理工大学工业软件学院 · Java Web 课程设计</small>
      </div>
    </section>

    <section class="login-panel">
      <div class="login-box">
        <div class="mobile-brand">
          <span class="brand-mark">知</span>
          <span class="brand-text"><strong>知行成绩</strong><span>ZHIXING GRADEBOOK</span></span>
        </div>
        <div class="login-kicker">WELCOME BACK</div>
        <h2>登录教务工作台</h2>
        <p class="login-desc">使用学校分配的角色账号进入系统，继续今天的教务工作。</p>

        <div v-if="route.query.expired" class="login-expired">
          登录状态已失效，请重新登录后继续操作。
        </div>

        <el-form ref="formRef" :model="form" :rules="rules" label-position="top" size="large" @submit.prevent="submit">
          <el-form-item label="账号" prop="username">
            <el-input v-model="form.username" placeholder="学号 / 工号 / 管理账号" :prefix-icon="User" autocomplete="username" />
          </el-form-item>
          <el-form-item label="密码" prop="password">
            <el-input
              v-model="form.password"
              type="password"
              show-password
              placeholder="请输入登录密码"
              :prefix-icon="Lock"
              autocomplete="current-password"
              @keyup.enter="submit"
            />
          </el-form-item>
          <div class="login-options">
            <el-checkbox v-model="remember">记住账号</el-checkbox>
            <span>演示环境 · 密码区分大小写</span>
          </div>
          <el-button class="login-submit" type="primary" size="large" :loading="loading" native-type="submit">
            进入系统
            <el-icon class="el-icon--right"><ArrowRight /></el-icon>
          </el-button>
        </el-form>

        <div class="demo-section">
          <div class="demo-title">
            <span>演示账号</span>
            <small>点击任意卡片自动填入</small>
          </div>
          <div class="demo-grid">
            <button
              v-for="demo in demos"
              :key="demo.username"
              type="button"
              class="demo-card"
              :class="[{ active: form.username === demo.username }, `demo-${demo.tone}`]"
              @click="fillDemo(demo)"
            >
              <span class="demo-icon"><component :is="demo.icon" /></span>
              <span class="demo-copy">
                <strong>{{ demo.role }}</strong>
                <small>{{ demo.caption }}</small>
              </span>
              <span class="demo-cred">
                <b>{{ demo.username }}</b>
                <i>{{ demo.password }}</i>
              </span>
            </button>
          </div>
        </div>

        <div class="login-foot">
          <span>Spring Boot 4 · Vue 3 · MySQL 8</span>
          <span>© 2026 知行成绩</span>
        </div>
      </div>
    </section>
  </div>
</template>

<style scoped>
.login-page {
  display: grid;
  min-height: 100vh;
  grid-template-columns: minmax(0, 1.08fr) minmax(480px, 0.92fr);
  background: var(--paper-2);
}

.login-story {
  position: relative;
  display: flex;
  min-height: 100vh;
  flex-direction: column;
  justify-content: space-between;
  overflow: hidden;
  padding: 40px 52px 36px;
  color: #fff;
  background:
    radial-gradient(circle at 15% 4%, rgba(219, 183, 116, 0.17), transparent 22rem),
    radial-gradient(circle at 87% 80%, rgba(68, 146, 123, 0.27), transparent 28rem),
    linear-gradient(148deg, #1c453a 0%, #12352c 48%, #0b2821 100%);
}

.story-grid {
  position: absolute;
  inset: 0;
  background-image: linear-gradient(rgba(255, 255, 255, 0.035) 1px, transparent 1px), linear-gradient(90deg, rgba(255, 255, 255, 0.035) 1px, transparent 1px);
  background-size: 48px 48px;
  mask-image: linear-gradient(150deg, #000 0%, transparent 76%);
}

.story-orbit {
  position: absolute;
  border: 1px solid rgba(232, 206, 155, 0.18);
  border-radius: 50%;
  pointer-events: none;
}

.orbit-one {
  top: -20vh;
  right: -24vw;
  width: 62vw;
  height: 62vw;
}

.orbit-two {
  top: 25vh;
  right: -10vw;
  width: 30vw;
  height: 30vw;
  border-style: dashed;
}

.watermark-glyph {
  position: absolute;
  right: 4vw;
  bottom: 7vh;
  color: rgba(255, 255, 255, 0.035);
  font-family: var(--font-serif);
  font-size: min(48vw, 630px);
  line-height: 0.8;
  user-select: none;
}

.story-top,
.story-main,
.story-bottom {
  position: relative;
  z-index: 2;
}

.story-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 20px;
}

.term-chip {
  padding: 7px 13px;
  border: 1px solid rgba(255, 255, 255, 0.16);
  border-radius: 99px;
  color: rgba(255, 255, 255, 0.6);
  background: rgba(255, 255, 255, 0.04);
  font-size: 11px;
  letter-spacing: 0.04em;
}

.story-main {
  max-width: 660px;
  margin-top: 12vh;
}

.eyebrow.light {
  color: #d8b980;
}

.story-main h1 {
  margin: 0;
  font-family: var(--font-serif);
  font-size: clamp(44px, 5vw, 78px);
  font-weight: 700;
  letter-spacing: 0.04em;
  line-height: 1.24;
}

.story-main h1 em {
  color: #e8c687;
  font-style: normal;
}

.story-main > p {
  max-width: 520px;
  margin: 26px 0 0;
  color: rgba(255, 255, 255, 0.63);
  font-size: 15px;
  line-height: 1.95;
}

.story-facts {
  display: flex;
  flex-wrap: wrap;
  gap: 36px;
  margin-top: 46px;
}

.story-facts div {
  padding-left: 16px;
  border-left: 1px solid rgba(228, 199, 145, 0.42);
}

.story-facts strong {
  display: block;
  color: #fff;
  font-family: var(--font-serif);
  font-size: 29px;
  font-weight: 600;
  line-height: 1.2;
}

.story-facts span {
  display: block;
  margin-top: 5px;
  color: rgba(255, 255, 255, 0.44);
  font-size: 11px;
  letter-spacing: 0.08em;
}

.story-bottom {
  max-width: 450px;
}

.story-bottom .quote-mark {
  display: block;
  height: 25px;
  color: #d7b47a;
  font-family: Georgia, serif;
  font-size: 50px;
  line-height: 1;
}

.story-bottom p {
  margin: 6px 0 14px;
  color: rgba(255, 255, 255, 0.68);
  font-family: var(--font-serif);
  font-size: 15px;
  line-height: 1.85;
}

.story-bottom small {
  color: rgba(255, 255, 255, 0.36);
  font-size: 11px;
  letter-spacing: 0.04em;
}

.login-panel {
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 32px clamp(24px, 4.5vw, 74px);
  background:
    radial-gradient(circle at 100% 0%, rgba(193, 149, 87, 0.09), transparent 22rem),
    #faf8f3;
}

.login-box {
  width: 100%;
  max-width: 500px;
}

.mobile-brand {
  display: none;
}

.login-kicker {
  margin-bottom: 10px;
  color: var(--clay);
  font-size: 11px;
  font-weight: 600;
  letter-spacing: 0.2em;
}

.login-box h2 {
  margin: 0;
  color: var(--ink);
  font-family: var(--font-serif);
  font-size: 35px;
  font-weight: 700;
  letter-spacing: 0.02em;
}

.login-desc {
  margin: 11px 0 25px;
  color: var(--muted);
  font-size: 13px;
  line-height: 1.7;
}

.login-expired {
  margin: -10px 0 19px;
  padding: 10px 13px;
  border: 1px solid #ecd8b4;
  border-radius: 10px;
  color: #8d6329;
  background: #fbf4e6;
  font-size: 12px;
}

.login-box :deep(.el-form-item) {
  margin-bottom: 19px;
}

.login-box :deep(.el-form-item__label) {
  padding-bottom: 6px;
  font-size: 13px;
}

.login-box :deep(.el-input__wrapper) {
  min-height: 48px;
  border-radius: 12px;
  background: #fff;
}

.login-options {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin: -3px 0 20px;
  color: var(--muted);
  font-size: 11px;
}

.login-submit {
  width: 100%;
  height: 50px;
  border-radius: 12px;
  font-size: 15px;
  letter-spacing: 0.08em;
}

.login-submit .el-icon {
  margin-left: 7px;
}

.demo-section {
  margin-top: 28px;
  padding-top: 21px;
  border-top: 1px solid var(--line);
}

.demo-title {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  margin-bottom: 12px;
}

.demo-title span {
  color: var(--ink);
  font-size: 13px;
  font-weight: 600;
}

.demo-title small {
  color: var(--muted);
  font-size: 11px;
}

.demo-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 9px;
}

.demo-card {
  display: flex;
  align-items: center;
  gap: 9px;
  min-width: 0;
  padding: 10px 10px;
  border: 1px solid var(--line);
  border-radius: 12px;
  text-align: left;
  background: rgba(255, 255, 255, 0.7);
  cursor: pointer;
  transition: 0.2s ease;
}

.demo-card:hover,
.demo-card.active {
  border-color: #a8c4bb;
  background: #fff;
  box-shadow: 0 8px 22px rgba(26, 61, 51, 0.07);
  transform: translateY(-1px);
}

.demo-icon {
  display: grid;
  width: 30px;
  height: 30px;
  flex: 0 0 30px;
  place-items: center;
  border-radius: 9px;
  color: var(--jade);
  background: var(--jade-soft);
  font-size: 15px;
}

.demo-clay .demo-icon {
  color: #a25a36;
  background: var(--clay-soft);
}

.demo-blue .demo-icon {
  color: #3d6890;
  background: var(--blue-soft);
}

.demo-gold .demo-icon {
  color: #97712c;
  background: var(--gold-soft);
}

.demo-copy {
  display: flex;
  min-width: 0;
  flex: 1;
  flex-direction: column;
}

.demo-copy strong {
  color: var(--text);
  font-size: 12px;
  font-weight: 600;
}

.demo-copy small {
  overflow: hidden;
  margin-top: 2px;
  color: var(--muted);
  font-size: 10px;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.demo-cred {
  display: none;
}

.login-foot {
  display: flex;
  justify-content: space-between;
  gap: 10px;
  margin-top: 26px;
  color: #a2aba6;
  font-size: 10px;
  letter-spacing: 0.03em;
}

@media (max-height: 820px) and (min-width: 961px) {
  .login-story {
    padding-top: 28px;
    padding-bottom: 24px;
  }

  .story-main {
    margin-top: 7vh;
  }

  .story-facts {
    margin-top: 28px;
  }

  .login-panel {
    padding-top: 22px;
    padding-bottom: 22px;
  }

  .demo-section {
    margin-top: 21px;
    padding-top: 16px;
  }
}

@media (max-width: 960px) {
  .login-page {
    display: block;
    background: #faf8f3;
  }

  .login-story {
    display: none;
  }

  .login-panel {
    min-height: 100vh;
    align-items: flex-start;
    padding: 36px 22px 34px;
  }

  .mobile-brand {
    display: flex;
    align-items: center;
    gap: 11px;
    margin-bottom: 32px;
  }

  .mobile-brand .brand-mark {
    color: #1b4036;
    background: linear-gradient(145deg, #f7edda, #e1c797);
    border-color: #d8c59e;
  }

  .mobile-brand .brand-text strong {
    color: var(--ink);
  }

  .mobile-brand .brand-text span {
    color: var(--muted);
  }
}

@media (max-width: 560px) {
  .login-panel {
    padding: 28px 18px 28px;
  }

  .login-box h2 {
    font-size: 30px;
  }

  .demo-grid {
    grid-template-columns: 1fr;
  }

  .demo-card {
    padding: 11px 12px;
  }

  .demo-cred {
    display: flex;
    flex-direction: column;
    align-items: flex-end;
    color: var(--muted);
    font-size: 10px;
  }

  .demo-cred b {
    color: var(--text-2);
    font-weight: 500;
  }

  .demo-cred i {
    margin-top: 2px;
    font-style: normal;
  }

  .login-foot {
    flex-direction: column;
    align-items: center;
    text-align: center;
  }
}
</style>
