<script setup lang="ts">
import { computed, nextTick, reactive, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage, type FormInstance, type FormRules } from 'element-plus'
import { Lock, User } from '@element-plus/icons-vue'
import { useAuthStore } from '../stores/auth'
import { errorMessage } from '../api/http'

const route = useRoute()
const router = useRouter()
const auth = useAuthStore()
const formRef = ref<FormInstance>()
const loading = ref(false)

type RoleKey = 'ADMIN' | 'ACADEMIC' | 'TEACHER' | 'STUDENT'
interface DemoAccount {
  key: RoleKey
  tab: string
  role: string
  caption: string
  username: string
  password: string
}

const rules: FormRules = {
  username: [{ required: true, message: '请输入账号', trigger: 'blur' }],
  password: [{ required: true, message: '请输入密码', trigger: 'blur' }],
}

const demos: DemoAccount[] = [
  { key: 'ADMIN', tab: '管理员', role: '系统管理员', caption: '基础数据与系统管理', username: 'admin', password: 'Admin@123' },
  { key: 'ACADEMIC', tab: '教务人员', role: '教务人员', caption: '教学班与成绩审核', username: 'jwc', password: 'Jwc@123' },
  { key: 'TEACHER', tab: '授课教师', role: '授课教师', caption: '成绩录入与提交', username: 'T2005', password: 'Teacher@123' },
  { key: 'STUDENT', tab: '学生', role: '学生', caption: '成绩查询与课表', username: '2025010101', password: 'Student@123' },
]
const activeRole = ref<RoleKey>('ADMIN')
const activeDemo = computed(() => demos.find((demo) => demo.key === activeRole.value) || demos[0])
const form = reactive({
  username: demos[0].username,
  password: demos[0].password,
})

function selectDemo(demo: DemoAccount) {
  activeRole.value = demo.key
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
    <div class="login-card">
      <section class="login-intro">
        <div class="intro-brand">
          <span class="intro-logo">成</span>
          <div>
            <strong>大学成绩管理系统</strong>
            <small>江西理工大学工业软件学院</small>
          </div>
        </div>
        <h1>高校成绩管理平台</h1>
        <p class="intro-desc">
          用于课程成绩录入、审核发布、学生成绩查询与教学数据分析的管理系统。
        </p>
        <ul class="intro-list">
          <li>管理员：基础数据、账号与操作日志</li>
          <li>教务：教学班排课、成绩审核与发布</li>
          <li>教师：本人教学班成绩录入与提交</li>
          <li>学生：成绩查询、成绩单与课表</li>
        </ul>
        <div class="intro-tech">Spring Boot 4 · Vue 3 · MySQL 8.4</div>
      </section>

      <section class="login-form-panel">
        <div class="mobile-brand">
          <span class="intro-logo">成</span>
          <div><strong>大学成绩管理系统</strong><small>江西理工大学工业软件学院</small></div>
        </div>
        <div class="role-tabs" role="tablist" aria-label="登录身份">
          <button
            v-for="demo in demos"
            :key="demo.key"
            type="button"
            role="tab"
            class="role-tab"
            :class="{ active: activeRole === demo.key }"
            :aria-selected="activeRole === demo.key"
            @click="selectDemo(demo)"
          >
            {{ demo.tab }}
          </button>
        </div>
        <h2>账号登录</h2>
        <p class="login-tip">点击上方身份可切换对应的登录账号，账号和密码会自动填入；登录后按角色进入对应页面。</p>

        <div v-if="route.query.expired" class="login-expired">
          登录状态已失效，请重新登录。
        </div>

        <el-form ref="formRef" :model="form" :rules="rules" label-position="top" size="large" @submit.prevent="submit">
          <el-form-item label="账号" prop="username">
            <el-input v-model="form.username" placeholder="请输入账号" :prefix-icon="User" autocomplete="username" />
          </el-form-item>
          <el-form-item label="密码" prop="password">
            <el-input
              v-model="form.password"
              type="password"
              show-password
              placeholder="请输入密码"
              :prefix-icon="Lock"
              autocomplete="current-password"
              @keyup.enter="submit"
            />
          </el-form-item>
          <div class="login-session-note">每次打开或刷新页面都需要重新登录，登录状态不会长期保存。</div>
          <el-button class="login-submit" type="primary" size="large" :loading="loading" native-type="submit">
            登录
          </el-button>
        </el-form>

        <div class="demo-section">
          <div class="demo-title">
            <span>当前身份的演示账号</span>
            <small>切换上方身份可自动切换账号</small>
          </div>
          <div class="demo-card">
            <div class="demo-copy">
              <strong>{{ activeDemo.role }}</strong>
              <small>{{ activeDemo.caption }}</small>
              <span>{{ activeDemo.username }} / {{ activeDemo.password }}</span>
            </div>
            <button type="button" class="fill-btn" @click="selectDemo(activeDemo)">填入</button>
          </div>
        </div>

        <div class="login-foot">Java Web应用课程设计 · 2026-2027学年第一学期</div>
      </section>
    </div>
    <footer class="login-copyright">江西理工大学工业软件学院 · 大学成绩管理系统</footer>
  </div>
</template>

<style scoped>
.login-page {
  display: flex;
  min-height: 100vh;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 30px 20px 22px;
  background: #f7f4ef;
}

.login-card {
  display: grid;
  width: min(900px, 100%);
  grid-template-columns: 390px minmax(0, 1fr);
  overflow: hidden;
  border: 1px solid #e2dfda;
  border-radius: 12px;
  background: #fff;
  box-shadow: 0 12px 36px rgba(31, 45, 61, 0.12);
}

.login-intro {
  display: flex;
  flex-direction: column;
  padding: 38px 34px 32px;
  color: #fff;
  background: #374151;
}

.intro-brand,
.mobile-brand {
  display: flex;
  align-items: center;
  gap: 10px;
}

.intro-logo {
  display: grid;
  width: 38px;
  height: 38px;
  flex: 0 0 38px;
  place-items: center;
  border-radius: 8px;
  color: #374151;
  background: #fff;
  font-size: 20px;
  font-weight: 700;
}

.intro-brand strong,
.mobile-brand strong {
  display: block;
  font-size: 16px;
  font-weight: 600;
}

.intro-brand small {
  display: block;
  margin-top: 3px;
  color: rgba(255, 255, 255, 0.68);
  font-size: 11px;
}

.login-intro h1 {
  margin: 40px 0 12px;
  font-size: 27px;
  font-weight: 600;
  letter-spacing: 0.02em;
}

.intro-desc {
  margin: 0;
  color: rgba(255, 255, 255, 0.78);
  font-size: 13px;
  line-height: 1.85;
}

.intro-list {
  margin: 30px 0 0;
  padding: 0;
  list-style: none;
  color: rgba(255, 255, 255, 0.86);
  font-size: 13px;
  line-height: 2.15;
}

.intro-list li::before {
  display: inline-block;
  width: 5px;
  height: 5px;
  margin: 0 9px 2px 0;
  border-radius: 50%;
  background: #efb37b;
  content: "";
}

.intro-tech {
  margin-top: auto;
  padding-top: 28px;
  color: rgba(255, 255, 255, 0.55);
  font-size: 11px;
  letter-spacing: 0.02em;
}

.login-form-panel {
  padding: 38px 40px 26px;
}

.mobile-brand {
  display: none;
  margin-bottom: 22px;
}

.mobile-brand strong {
  color: #1f2937;
}

.mobile-brand small {
  display: block;
  margin-top: 2px;
  color: #7c8799;
  font-size: 11px;
}

.login-form-panel h2 {
  margin: 0;
  color: #1f2937;
  font-size: 22px;
  font-weight: 600;
}

.login-tip {
  margin: 8px 0 22px;
  color: #8a94a6;
  font-size: 12.5px;
  line-height: 1.6;
}

.login-expired {
  margin: -8px 0 16px;
  padding: 9px 12px;
  border: 1px solid #e9d5b5;
  border-radius: 6px;
  color: #855d22;
  background: #fff8eb;
  font-size: 12px;
}

.login-form-panel :deep(.el-form-item) {
  margin-bottom: 17px;
}

.login-form-panel :deep(.el-form-item__label) {
  padding-bottom: 4px;
}

.login-form-panel :deep(.el-input__wrapper) {
  min-height: 42px;
  border-radius: 6px;
}

.role-tabs {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 4px;
  margin: 0 -4px 22px;
  border-bottom: 1px solid #edf0f4;
}

.role-tab {
  position: relative;
  padding: 2px 4px 12px;
  border: none;
  background: transparent;
  color: #7c8799;
  font-family: inherit;
  font-size: 13px;
  white-space: nowrap;
  cursor: pointer;
}

.role-tab:hover {
  color: #374151;
}

.role-tab.active {
  color: #d46211;
  font-weight: 600;
}

.role-tab.active::after {
  position: absolute;
  right: 0;
  bottom: -1px;
  left: 0;
  height: 2px;
  border-radius: 2px 2px 0 0;
  background: #d46211;
  content: "";
}

.role-tab:focus-visible {
  outline: 2px solid #d46211;
  outline-offset: 2px;
}

.login-session-note {
  margin: -3px 0 15px;
  color: #8a94a6;
  font-size: 12px;
  line-height: 1.6;
}

.login-submit {
  width: 100%;
  height: 42px;
  font-size: 14px;
}

.demo-section {
  margin-top: 22px;
  padding-top: 17px;
  border-top: 1px solid #edf0f4;
}

.demo-title {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  margin-bottom: 10px;
}

.demo-title span {
  color: #374151;
  font-size: 13px;
  font-weight: 600;
}

.demo-title small {
  color: #9aa4b4;
  font-size: 11px;
}

.demo-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 8px;
}

.demo-card {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 6px;
  width: 100%;
  min-width: 0;
  padding: 10px 12px;
  border: 1px solid #e4e7ed;
  border-radius: 6px;
  background: #fafbfd;
}

.demo-copy {
  display: flex;
  min-width: 0;
  flex-direction: column;
  gap: 1px;
}

.demo-copy strong {
  color: #374151;
  font-size: 12px;
  font-weight: 600;
}

.demo-copy small {
  overflow: hidden;
  color: #8a94a6;
  font-size: 10px;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.demo-copy span {
  margin-top: 2px;
  overflow: hidden;
  color: #647084;
  font-family: "Consolas", "Microsoft YaHei", monospace;
  font-size: 10px;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.fill-btn {
  flex: 0 0 auto;
  padding: 4px 8px;
  border: 1px solid #eed2b8;
  border-radius: 4px;
  color: #d46211;
  background: #fff;
  font-size: 11px;
  cursor: pointer;
}

.fill-btn:hover {
  border-color: #d46211;
  background: #fff8f1;
}

.login-foot {
  margin-top: 20px;
  color: #9aa4b4;
  font-size: 11px;
  text-align: center;
}

.login-copyright {
  margin-top: 16px;
  color: #8b97a8;
  font-size: 11px;
}

@media (max-width: 820px) {
  .login-page {
    justify-content: flex-start;
    padding: 26px 14px 20px;
  }

  .login-card {
    display: block;
    max-width: 470px;
  }

  .login-intro {
    display: none;
  }

  .login-form-panel {
    padding: 26px 22px 22px;
  }

  .mobile-brand {
    display: flex;
  }
}

@media (max-width: 460px) {
  .login-page {
    padding: 14px 10px 16px;
  }

  .login-form-panel {
    padding: 22px 16px 18px;
  }

  .login-form-panel h2 {
    font-size: 20px;
  }

  .demo-grid {
    grid-template-columns: 1fr;
  }
}
</style>
