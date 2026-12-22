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
  tone: 'jade',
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
  position: relative;
  overflow: hidden;
  padding: 20px 21px 18px;
  transition: transform 0.22s ease, box-shadow 0.22s ease;
}

.stat-card:hover {
  transform: translateY(-2px);
  box-shadow: var(--shadow);
}

.stat-card::after {
  position: absolute;
  right: -28px;
  bottom: -38px;
  width: 120px;
  height: 120px;
  border-radius: 50%;
  background: var(--stat-soft, var(--jade-soft));
  content: "";
  opacity: 0.72;
}

.stat-top {
  position: relative;
  z-index: 1;
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.stat-label {
  color: var(--muted);
  font-size: 12px;
  letter-spacing: 0.04em;
}

.stat-icon {
  display: grid;
  width: 35px;
  height: 35px;
  place-items: center;
  border-radius: 11px;
  color: var(--stat-color, var(--jade));
  background: var(--stat-soft, var(--jade-soft));
  font-size: 17px;
}

.stat-value {
  position: relative;
  z-index: 1;
  margin-top: 13px;
  color: var(--ink);
  font-family: var(--font-serif);
  font-size: 32px;
  font-weight: 700;
  letter-spacing: -0.02em;
  line-height: 1;
}

.stat-value small {
  margin-left: 4px;
  color: var(--muted);
  font-family: var(--font-sans);
  font-size: 13px;
  font-weight: 400;
}

.stat-hint {
  position: relative;
  z-index: 1;
  margin-top: 10px;
  color: var(--muted);
  font-size: 11px;
  line-height: 1.5;
}

.stat-jade {
  --stat-color: #1e6a58;
  --stat-soft: #e8f2ee;
}

.stat-clay {
  --stat-color: #ae5e38;
  --stat-soft: #f8ece3;
}

.stat-blue {
  --stat-color: #3c6990;
  --stat-soft: #eaf1f7;
}

.stat-gold {
  --stat-color: #9d762d;
  --stat-soft: #f8f0df;
}

.stat-slate {
  --stat-color: #5c6f69;
  --stat-soft: #edf1ef;
}
</style>
