import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '../zhuangtai/DengluZhuangtai'
import type { Role } from '../Leixing'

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
      component: () => import('../shitu/DengluYe.vue'),
      meta: { public: true, title: '登录' },
    },
    {
      path: '/',
      component: () => import('../buju/ZhengtiBuju.vue'),
      redirect: '/dashboard',
      children: [
        {
          path: 'dashboard',
          name: 'dashboard',
          component: () => import('../shitu/Gongzuotai.vue'),
          meta: { title: '工作台' },
        },
        {
          path: 'offerings',
          name: 'offerings',
          component: () => import('../shitu/JiaoxuebanGuanli.vue'),
          meta: { roles: ['ADMIN', 'ACADEMIC'], title: '教学班管理' },
        },
        {
          path: 'review',
          name: 'review',
          component: () => import('../shitu/JiaoxuebanGuanli.vue'),
          props: { reviewMode: true },
          meta: { roles: ['ACADEMIC'], title: '成绩审核' },
        },
        {
          path: 'my-classes',
          name: 'my-classes',
          component: () => import('../shitu/WodeJiaoxueban.vue'),
          meta: { roles: ['TEACHER'], title: '我的教学班' },
        },
        {
          path: 'classes/:id/grades',
          name: 'grade-sheet',
          component: () => import('../shitu/ChengjiMingxiYe.vue'),
          meta: { roles: ['ADMIN', 'ACADEMIC', 'TEACHER'], title: '成绩明细' },
        },
        {
          path: 'analytics',
          name: 'analytics',
          component: () => import('../shitu/ChengjiFenxi.vue'),
          meta: { roles: ['ADMIN', 'ACADEMIC', 'TEACHER'], title: '成绩分析' },
        },
        {
          path: 'my-grades',
          name: 'my-grades',
          component: () => import('../shitu/WodeChengji.vue'),
          meta: { roles: ['STUDENT'], title: '我的成绩' },
        },
        {
          path: 'transcript',
          name: 'transcript',
          component: () => import('../shitu/ChengjiDan.vue'),
          meta: { roles: ['STUDENT'], title: '成绩单' },
        },
        {
          path: 'schedule',
          name: 'schedule',
          component: () => import('../shitu/WodeKebiao.vue'),
          meta: { roles: ['STUDENT'], title: '我的课表' },
        },
        {
          path: 'base/:section',
          name: 'base-data',
          component: () => import('../shitu/JichuShuju.vue'),
          meta: { roles: ['ADMIN'], title: '基础数据' },
        },
        {
          path: 'system/users',
          name: 'users',
          component: () => import('../shitu/xitong/YonghuYe.vue'),
          meta: { roles: ['ADMIN'], title: '用户管理' },
        },
        {
          path: 'system/logs',
          name: 'logs',
          component: () => import('../shitu/xitong/RizhiYe.vue'),
          meta: { roles: ['ADMIN'], title: '操作日志' },
        },
      ],
    },
    {
      path: '/:pathMatch(.*)*',
      name: 'not-found',
      component: () => import('../shitu/WeiZhaodaoYe.vue'),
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
