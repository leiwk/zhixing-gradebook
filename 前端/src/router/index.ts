import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '../stores/auth'
import type { Role } from '../types'

declare module 'vue-router' {
  interface RouteMeta {
    public?: boolean
    roles?: Role[]
    title?: string
  }
}

const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: '/login',
      name: 'login',
      component: () => import('../views/LoginView.vue'),
      meta: { public: true, title: '登录' },
    },
    {
      path: '/',
      component: () => import('../layout/AppShell.vue'),
      redirect: '/dashboard',
      children: [
        {
          path: 'dashboard',
          name: 'dashboard',
          component: () => import('../views/DashboardView.vue'),
          meta: { title: '工作台' },
        },
        {
          path: 'offerings',
          name: 'offerings',
          component: () => import('../views/TeachingClassesView.vue'),
          meta: { roles: ['ADMIN', 'ACADEMIC'], title: '教学班管理' },
        },
        {
          path: 'review',
          name: 'review',
          component: () => import('../views/TeachingClassesView.vue'),
          props: { reviewMode: true },
          meta: { roles: ['ACADEMIC'], title: '成绩审核' },
        },
        {
          path: 'my-classes',
          name: 'my-classes',
          component: () => import('../views/TeacherClassesView.vue'),
          meta: { roles: ['TEACHER'], title: '我的教学班' },
        },
        {
          path: 'classes/:id/grades',
          name: 'grade-sheet',
          component: () => import('../views/GradeSheetView.vue'),
          meta: { roles: ['ADMIN', 'ACADEMIC', 'TEACHER'], title: '成绩明细' },
        },
        {
          path: 'analytics',
          name: 'analytics',
          component: () => import('../views/AnalyticsView.vue'),
          meta: { roles: ['ADMIN', 'ACADEMIC', 'TEACHER'], title: '成绩分析' },
        },
        {
          path: 'my-grades',
          name: 'my-grades',
          component: () => import('../views/MyGradesView.vue'),
          meta: { roles: ['STUDENT'], title: '我的成绩' },
        },
        {
          path: 'transcript',
          name: 'transcript',
          component: () => import('../views/TranscriptView.vue'),
          meta: { roles: ['STUDENT'], title: '成绩单' },
        },
        {
          path: 'schedule',
          name: 'schedule',
          component: () => import('../views/ScheduleView.vue'),
          meta: { roles: ['STUDENT'], title: '我的课表' },
        },
        {
          path: 'base/:section',
          name: 'base-data',
          component: () => import('../views/BaseDataView.vue'),
          meta: { roles: ['ADMIN'], title: '基础数据' },
        },
        {
          path: 'system/users',
          name: 'users',
          component: () => import('../views/system/UsersView.vue'),
          meta: { roles: ['ADMIN'], title: '用户管理' },
        },
        {
          path: 'system/logs',
          name: 'logs',
          component: () => import('../views/system/LogsView.vue'),
          meta: { roles: ['ADMIN'], title: '操作日志' },
        },
      ],
    },
    {
      path: '/:pathMatch(.*)*',
      name: 'not-found',
      component: () => import('../views/NotFoundView.vue'),
      meta: { public: true, title: '页面未找到' },
    },
  ],
  scrollBehavior: () => ({ top: 0 }),
})

router.beforeEach(async (to) => {
  const auth = useAuthStore()
  if (to.meta.public) {
    if (to.path === '/login' && auth.isLoggedIn) return '/dashboard'
    return true
  }
  if (!auth.token) {
    return { path: '/login', query: { redirect: to.fullPath } }
  }
  if (!auth.profile) {
    try {
      await auth.refreshMe()
    } catch {
      auth.logout()
      return { path: '/login', query: { redirect: to.fullPath } }
    }
  }
  if (to.meta.roles && auth.profile && !to.meta.roles.includes(auth.profile.role)) {
    return '/dashboard'
  }
  return true
})

router.afterEach((to) => {
  document.title = `${to.meta.title || '工作台'} - 大学成绩管理系统`
})

export default router
