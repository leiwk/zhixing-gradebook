<script setup lang="ts">
import { computed, type Component } from 'vue'
import { useRoute } from 'vue-router'
import PageHeader from '../zujian/YemianBiaoti.vue'
import MajorPanel from './jichu/ZhuanyeMianban.vue'
import ClassPanel from './jichu/BanjiMianban.vue'
import StudentPanel from './jichu/XueshengMianban.vue'
import TeacherPanel from './jichu/JiaoshiMianban.vue'
import CoursePanel from './jichu/KechengMianban.vue'
import SemesterPanel from './jichu/XueqiMianban.vue'

interface SectionConfig {
  title: string
  eyebrow: string
  subtitle: string
  component: Component
}

const sections: Record<string, SectionConfig> = {
  majors: {
    title: '专业管理',
    eyebrow: 'ACADEMIC FOUNDATION',
    subtitle: '维护学院开设的专业代码、授予学位与学制。专业下仍有班级时不可删除。',
    component: MajorPanel,
  },
  classes: {
    title: '班级管理',
    eyebrow: 'ACADEMIC FOUNDATION',
    subtitle: '按专业与年级维护行政班信息。行政班是教学班选课名单生成的基础单位。',
    component: ClassPanel,
  },
  students: {
    title: '学生管理',
    eyebrow: 'STUDENT RECORDS',
    subtitle: '维护学生学籍档案。新建学生时系统会同步创建登录账号，并自动加入当前学期尚在草稿阶段的教学班。',
    component: StudentPanel,
  },
  teachers: {
    title: '教师管理',
    eyebrow: 'FACULTY RECORDS',
    subtitle: '维护教师工号、职称、院系与联系方式，教师账号随档案自动创建并保持同步。',
    component: TeacherPanel,
  },
  courses: {
    title: '课程管理',
    eyebrow: 'CURRICULUM CATALOG',
    subtitle: '维护课程库、学分学时与成绩权重。成绩权重决定总评计算口径，已有教学班的课程不可修改权重。',
    component: CoursePanel,
  },
  semesters: {
    title: '学期管理',
    eyebrow: 'SEMESTER CALENDAR',
    subtitle: '维护教学学期与起止日期，并指定唯一的当前学期（如 2026-2027 学年第一学期）。',
    component: SemesterPanel,
  },
}

const route = useRoute()
const current = computed(() => sections[String(route.params.section)] || sections.majors)
</script>

<template>
  <div class="page">
    <PageHeader :title="current.title" :eyebrow="current.eyebrow" :subtitle="current.subtitle" />
    <component :is="current.component" :key="route.params.section" />
  </div>
</template>
