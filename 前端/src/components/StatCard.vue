<script setup lang="ts">
import type { Component } from 'vue'

withDefaults(defineProps<{
  label: string
  value: string | number
  hint?: string
  icon?: Component
  tone?: 'jade' | 'clay' | 'blue' | 'gold' | 'slate'
  suffix?: string
}>(), {
  tone: 'blue',
})
</script>

<template>
  <div class="stat-card card" :class="`stat-${tone}`">
    <div class="stat-top">
      <span class="stat-label">{{ label }}</span>
      <span v-if="icon" class="stat-icon"><component :is="icon" /></span>
    </div>
    <div class="stat-value">
      {{ value }}<small v-if="suffix">{{ suffix }}</small>
    </div>
    <div v-if="hint" class="stat-hint">{{ hint }}</div>
  </div>
</template>

<style scoped>
.stat-card {
  min-height: 118px;
  padding: 17px 18px 15px;
  border-radius: 10px;
  background: #fff;
  border: 1px solid #e4e7ed;
  box-shadow: 0 1px 2px rgba(15, 23, 42, 0.03);
}

.stat-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
}

.stat-label {
  color: #647084;
  font-size: 13px;
}

.stat-icon {
  display: grid;
  width: 34px;
  height: 34px;
  flex: 0 0 34px;
  place-items: center;
  border-radius: 8px;
  color: #d46211;
  background: #fcefe1;
  font-size: 17px;
}

.stat-value {
  margin-top: 9px;
  color: #1f2937;
  font-family: var(--font-sans);
  font-size: 27px;
  font-weight: 600;
  letter-spacing: 0;
  line-height: 1.25;
}

.stat-value small {
  margin-left: 4px;
  color: #7c8799;
  font-size: 12px;
  font-weight: 400;
}

.stat-hint {
  margin-top: 6px;
  color: #8a94a6;
  font-size: 12px;
  line-height: 1.55;
}

.stat-clay .stat-icon {
  color: #c57226;
  background: #fdf4e8;
}

.stat-gold .stat-icon {
  color: #a56b16;
  background: #fff7e6;
}

.stat-slate .stat-icon {
  color: #64748b;
  background: #f1f4f8;
}

.stat-jade .stat-icon {
  color: #d46211;
  background: #fcefe1;
}

.stat-blue .stat-icon {
  color: #d46211;
  background: #fcefe1;
}
</style>
