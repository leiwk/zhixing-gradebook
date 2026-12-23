<script setup lang="ts">
import { nextTick, reactive, ref } from 'vue'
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
const remembered = localStorage.getItem('zhixing_remember') || ''
const form = reactive({
  username: remembered,
  password: '',
})
const remember = ref(Boolean(remembered))

const rules: FormRules = {
  username: [{ required: true, message: '请输入账号', trigger: 'blur' }],
  password: [{ required: true, message: '请输入密码', trigger: 'blur' }],
}

const demos = [
  { role: '系统管理员', caption: '基础数据与系统管理', username: 'admin', password: 'Admin@123' },
  { role: '教务人员', caption: '教学班与成绩审核', username: 'jwc', password: 'Jwc@123' },
  { role: '授课教师', caption: '成绩录入与提交', username: 'T2005', password: 'Teacher@123' },
  { role: '学生', caption: '成绩查询与课表', username: '2025010101', password: 'Student@123' },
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
        <h2>账号登录</h2>
        <p class="login-tip">请输入账号和密码，登录后系统将根据账号角色显示对应功能。</p>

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
          <div class="login-options">
            <el-checkbox v-model="remember">记住账号</el-checkbox>
            <span>演示账号密码见下方</span>
          </div>
          <el-button class="login-submit" type="primary" size="large" :loading="loading" native-type="submit">
            登录
          </el-button>
        </el-form>

        <div class="demo-section">
          <div class="demo-title">
            <span>演示账号</span>
            <small>点击“填入”可自动填写账号和密码</small>
          </div>
          <div class="demo-grid">
            <div v-for="demo in demos" :key="demo.username" class="demo-card">
              <div class="demo-copy">
                <strong>{{ demo.role }}</strong>
                <small>{{ demo.caption }}</small>
                <span>{{ demo.username }} / {{ demo.password }}</span>
              </div>
              <button type="button" class="fill-btn" @click="fillDemo(demo)">填入</button>
            </div>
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
  background: #eef2f8;
}

.login-card {
  display: grid;
  width: min(900px, 100%);
  grid-template-columns: 390px minmax(0, 1fr);
  overflow: hidden;
  border: 1px solid #e1e6ef;
  border-radius: 12px;
  background: #fff;
  box-shadow: 0 12px 36px rgba(31, 45, 61, 0.12);
}

.login-intro {
  display: flex;
  flex-direction: column;
  padding: 38px 34px 32px;
  color: #fff;
  background: #24456e;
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
  color: #24456e;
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
  background: #9bbcff;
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

.login-options {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin: -3px 0 17px;
  color: #8a94a6;
  font-size: 12px;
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
  min-width: 0;
  padding: 9px 10px;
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
  border: 1px solid #c9d8f4;
  border-radius: 4px;
  color: #2f6fed;
  background: #fff;
  font-size: 11px;
  cursor: pointer;
}

.fill-btn:hover {
  border-color: #2f6fed;
  background: #f2f7ff;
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
