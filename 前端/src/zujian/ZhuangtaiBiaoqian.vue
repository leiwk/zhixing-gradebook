<script setup lang="ts">
import { computed } from 'vue'
import {
  GRADE_STATUS,
  SEMESTER_STATUS,
  STUDENT_STATUS,
  TEACHER_STATUS,
  USER_STATUS,
} from '../gongju/Changliang'

const props = withDefaults(defineProps<{
  status: string | null | undefined
  kind?: 'grade' | 'semester' | 'student' | 'teacher' | 'user'
  label?: string
  dot?: boolean
}>(), {
  kind: 'grade',
  dot: true,
})

const maps = {
  grade: GRADE_STATUS,
  semester: SEMESTER_STATUS,
  student: STUDENT_STATUS,
  teacher: TEACHER_STATUS,
  user: USER_STATUS,
}

const item = computed(() => {
  if (!props.status) return { label: '—', tone: 'gray' }
  return maps[props.kind][props.status] || { label: props.status, tone: 'gray' }
})
</script>

<template>
  <span class="status-pill" :class="[`tone-${item.tone}`, { 'no-dot': !dot }]">
    {{ label || item.label }}
  </span>
</template>
