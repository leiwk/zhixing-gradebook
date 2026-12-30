import { WEEKDAY_NAMES } from './Changliang'
import type { TeachingClass } from '../Leixing'

export function pad(value: number): string {
  return String(value).padStart(2, '0')
}

export function formatDateTime(value?: string | null): string {
  if (!value) return '—'
  return value.replace('T', ' ').slice(0, 16)
}

export function formatDate(value?: string | null): string {
  if (!value) return '—'
  return String(value).slice(0, 10)
}

export function formatShortDate(value?: string | null): string {
  if (!value) return '—'
  return String(value).replace('T', ' ').slice(5, 16)
}

export function dateRange(start?: string | null, end?: string | null): string {
  return `${formatDate(start)} 至 ${formatDate(end)}`
}

export function scheduleText(tc: Pick<TeachingClass, 'weekday' | 'startSection' | 'endSection' | 'classroom' | 'weeks'>): string {
  return `${WEEKDAY_NAMES[tc.weekday]} 第${tc.startSection}-${tc.endSection}节 · ${tc.classroom}`
}

export function weekRangeText(tc: Pick<TeachingClass, 'weeks' | 'classroom'>): string {
  return `${tc.weeks} · ${tc.classroom}`
}

export function scoreText(value?: number | string | null, digits = 1): string {
  if (value === null || value === undefined || value === '') return '—'
  const number = Number(value)
  if (Number.isNaN(number)) return String(value)
  return number.toFixed(digits)
}

export function compactScore(value?: number | string | null): string {
  if (value === null || value === undefined || value === '') return '—'
  const number = Number(value)
  if (Number.isNaN(number)) return String(value)
  return String(Math.round(number * 100) / 100)
}

export function percentText(value?: number | string | null): string {
  if (value === null || value === undefined) return '—'
  return `${Number(value).toFixed(1)}%`
}

export function greeting(): string {
  const hour = new Date().getHours()
  if (hour < 6) return '夜深了'
  if (hour < 11) return '上午好'
  if (hour < 14) return '中午好'
  if (hour < 18) return '下午好'
  return '晚上好'
}

export function todayLabel(): string {
  const now = new Date()
  const weeks = ['日', '一', '二', '三', '四', '五', '六']
  return `${now.getFullYear()}年${now.getMonth() + 1}月${now.getDate()}日 · 星期${weeks[now.getDay()]}`
}

export function weightText(tc: Pick<TeachingClass, 'usualWeight' | 'midtermWeight' | 'finalWeight'>): string {
  return `平时 ${tc.usualWeight}% · 期中 ${tc.midtermWeight}% · 期末 ${tc.finalWeight}%`
}

export function initialOf(name?: string | null): string {
  return name?.trim().slice(0, 1) || '知'
}
