<script setup lang="ts">
import { computed, onBeforeUnmount, reactive, ref, watch, type Component } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  ArrowDown,
  Calendar,
  Collection,
  DataBoard,
  EditPen,
  List,
  Lock,
  Menu,
  Notebook,
  OfficeBuilding,
  Reading,
  School,
  Setting,
  SwitchButton,
  Tickets,
  TrendCharts,
  User,
  UserFilled,
} from '@element-plus/icons-vue'
import { useAuthStore } from '../zhuangtai/DengluZhuangtai'
import { http, errorMessage } from '../jiekou/Qingqiu'
import { ROLE_LABELS, ROLE_SHORT } from '../gongju/Changliang'
import { initialOf, todayLabel } from '../gongju/Geshihua'

interface MenuItem {
  label: string
  path: string
  icon: Component
}

interface MenuGroup {
  title?: string
  items: MenuItem[]
}

const route = useRoute()
const router = useRouter()
const auth = useAuthStore()
const mobileOpen = ref(false)

const role = computed(() => auth.profile?.role || 'STUDENT')
const displayName = computed(() => auth.profile?.displayName || '访客')
const roleLabel = computed(() => ROLE_LABELS[role.value] || role.value)
const avatarInitial = computed(() => initialOf(displayName.value))

const menus = computed<MenuGroup[]>(() => {
  switch (role.value) {
    case 'ADMIN':
      return [
        { items: [{ label: '工作台', path: '/dashboard', icon: DataBoard }] },
        {
          title: '教务运行',
          items: [
            { label: '教学班管理', path: '/offerings', icon: Collection },
            { label: '成绩分析', path: '/analytics', icon: TrendCharts },
          ],
        },
        {
          title: '基础数据',
          items: [
            { label: '专业管理', path: '/base/majors', icon: School },
            { label: '班级管理', path: '/base/classes', icon: OfficeBuilding },
            { label: '学生管理', path: '/base/students', icon: User },
            { label: '教师管理', path: '/base/teachers', icon: UserFilled },
            { label: '课程管理', path: '/base/courses', icon: Notebook },
            { label: '学期管理', path: '/base/semesters', icon: Calendar },
          ],
        },
        {
          title: '系统管理',
          items: [
            { label: '用户管理', path: '/system/users', icon: Setting },
            { label: '操作日志', path: '/system/logs', icon: List },
          ],
        },
      ]
    case 'ACADEMIC':
      return [
        { items: [{ label: '工作台', path: '/dashboard', icon: DataBoard }] },
        {
          title: '教务运行',
          items: [
            { label: '教学班管理', path: '/offerings', icon: Collection },
            { label: '成绩审核', path: '/review', icon: EditPen },
            { label: '成绩分析', path: '/analytics', icon: TrendCharts },
          ],
        },
      ]
    case 'TEACHER':
      return [
        { items: [{ label: '工作台', path: '/dashboard', icon: DataBoard }] },
        {
          title: '教学运行',
          items: [
            { label: '我的教学班', path: '/my-classes', icon: Reading },
            { label: '成绩分析', path: '/analytics', icon: TrendCharts },
          ],
        },
      ]
    default:
      return [
        { items: [{ label: '工作台', path: '/dashboard', icon: DataBoard }] },
        {
          title: '学业中心',
          items: [
            { label: '我的成绩', path: '/my-grades', icon: Tickets },
            { label: '成绩单', path: '/transcript', icon: Notebook },
            { label: '我的课表', path: '/schedule', icon: Calendar },
          ],
        },
      ]
  }
})

function closeMobile() {
  mobileOpen.value = false
  document.body.style.overflow = ''
}

function toggleMobile() {
  mobileOpen.value = !mobileOpen.value
  document.body.style.overflow = mobileOpen.value ? 'hidden' : ''
}

watch(() => route.fullPath, closeMobile)
onBeforeUnmount(() => {
  document.body.style.overflow = ''
})

// Change password dialog
const pwdVisible = ref(false)
const pwdLoading = ref(false)
const pwdForm = reactive({ oldPassword: '', newPassword: '', confirmPassword: '' })

function openPasswordDialog() {
  pwdForm.oldPassword = ''
  pwdForm.newPassword = ''
  pwdForm.confirmPassword = ''
  pwdVisible.value = true
}

async function submitPassword() {
  if (!pwdForm.oldPassword) {
    ElMessage.warning('请输入原密码')
    return
  }
  if (pwdForm.newPassword.length < 8 || !/[A-Za-z]/.test(pwdForm.newPassword) || !/\d/.test(pwdForm.newPassword)) {
    ElMessage.warning('新密码至少 8 位，且需同时包含字母和数字')
    return
  }
  if (pwdForm.newPassword !== pwdForm.confirmPassword) {
    ElMessage.warning('两次输入的新密码不一致')
    return
  }
  pwdLoading.value = true
  try {
    await http.put('/auth/password', {
      oldPassword: pwdForm.oldPassword,
      newPassword: pwdForm.newPassword,
    })
    ElMessage.success('密码修改成功，下次登录请使用新密码')
    pwdVisible.value = false
  } catch (error) {
    ElMessage.error(errorMessage(error))
  } finally {
    pwdLoading.value = false
  }
}

async function handleUserCommand(command: string) {
  if (command === 'password') {
    openPasswordDialog()
    return
  }
  try {
    await ElMessageBox.confirm('退出后需要重新输入账号和密码，确定退出吗？', '退出登录', {
      confirmButtonText: '退出',
      cancelButtonText: '取消',
      type: 'warning',
    })
    auth.logout()
    await router.replace('/login')
  } catch {
    // cancelled
  }
}
</script>

<template>
  <div class="app-shell">
    <div v-if="mobileOpen" class="sidebar-backdrop" @click="closeMobile" />
    <aside class="sidebar" :class="{ open: mobileOpen }">
      <div class="sidebar-inner">
        <router-link class="brand" to="/dashboard">
          <span class="brand-mark">成</span>
          <span class="brand-text">
            <strong>大学成绩管理系统</strong>
            <span>教务管理平台</span>
          </span>
        </router-link>

        <nav class="sidebar-scroll" aria-label="主导航">
          <div v-for="(group, gi) in menus" :key="gi" class="menu-group">
            <div v-if="group.title" class="menu-title">{{ group.title }}</div>
            <router-link
              v-for="item in group.items"
              :key="item.path"
              class="menu-link"
              :to="item.path"
              @click="closeMobile"
            >
              <el-icon><component :is="item.icon" /></el-icon>
              <span>{{ item.label }}</span>
            </router-link>
          </div>
        </nav>

        <div class="sidebar-foot">
          <strong>江西理工大学工业软件学院</strong>
          Java Web 课程设计 · 2026
        </div>
      </div>
    </aside>

    <div class="main-area">
      <header class="topbar">
        <div class="topbar-left">
          <button class="mobile-menu-btn" type="button" aria-label="打开导航菜单" @click="toggleMobile">
            <el-icon :size="19"><Menu /></el-icon>
          </button>
          <div class="topbar-crumb">
            <span class="crumb-parent">大学成绩管理系统</span>
            <span class="crumb-parent">/</span>
            <b>{{ route.meta.title || '工作台' }}</b>
          </div>
        </div>
        <div class="topbar-right">
          <span class="topbar-date">{{ todayLabel() }}</span>
          <el-dropdown trigger="click" @command="handleUserCommand">
            <button class="user-chip" type="button">
              <span class="user-avatar">{{ avatarInitial }}</span>
              <span class="user-meta">
                <strong>{{ displayName }}</strong>
                <span>{{ roleLabel }}<template v-if="auth.profile?.linkedNo"> · {{ auth.profile.linkedNo }}</template></span>
              </span>
              <el-icon size="12" color="#8a9691"><ArrowDown /></el-icon>
            </button>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item disabled>
                  <span class="muted">当前角色：{{ roleLabel }}</span>
                </el-dropdown-item>
                <el-dropdown-item divided command="password">
                  <el-icon><Lock /></el-icon>修改密码
                </el-dropdown-item>
                <el-dropdown-item command="logout">
                  <el-icon><SwitchButton /></el-icon>退出登录
                </el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </header>

      <main class="content">
        <router-view />
      </main>
    </div>

    <el-dialog v-model="pwdVisible" title="修改登录密码" width="480px" :close-on-click-modal="false">
      <p class="form-hint">为了账号安全，新密码至少 8 位，并同时包含字母和数字。修改后请使用新密码重新登录。</p>
      <el-form label-position="top" @submit.prevent="submitPassword">
        <el-form-item label="原密码">
          <el-input v-model="pwdForm.oldPassword" type="password" show-password placeholder="请输入当前密码" />
        </el-form-item>
        <el-form-item label="新密码">
          <el-input v-model="pwdForm.newPassword" type="password" show-password placeholder="至少 8 位，包含字母和数字" />
        </el-form-item>
        <el-form-item label="确认新密码">
          <el-input v-model="pwdForm.confirmPassword" type="password" show-password placeholder="请再次输入新密码" @keyup.enter="submitPassword" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="pwdVisible = false">取消</el-button>
        <el-button type="primary" :loading="pwdLoading" @click="submitPassword">确认修改</el-button>
      </template>
    </el-dialog>
  </div>
</template>
