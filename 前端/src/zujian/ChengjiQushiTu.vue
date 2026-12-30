<script setup lang="ts">
import { computed } from 'vue'
import type { TrendItem } from '../Leixing'

const props = defineProps<{ items: TrendItem[] }>()

const W = 720
const H = 260
const PAD = { left: 42, right: 22, top: 24, bottom: 46 }
const chartW = W - PAD.left - PAD.right
const chartH = H - PAD.top - PAD.bottom

function xAt(index: number): number {
  if (props.items.length <= 1) return PAD.left + chartW / 2
  return PAD.left + (chartW * index) / (props.items.length - 1)
}

function yAt(value: number): number {
  return PAD.top + ((100 - value) / 100) * chartH
}

const averagePoints = computed(() => props.items.map((item, index) => `${xAt(index)},${yAt(Number(item.averageScore))}`).join(' '))
const passPoints = computed(() => props.items.map((item, index) => `${xAt(index)},${yAt(Number(item.passRate))}`).join(' '))
const grid = [0, 20, 40, 60, 80, 100]
</script>

<template>
  <div class="trend-chart">
    <div v-if="items.length === 0" class="empty-block">
      <p>暂无可用于趋势分析的已发布成绩</p>
    </div>
    <template v-else>
      <div class="chart-legend">
        <span><i class="legend-dot legend-avg"></i>平均分</span>
        <span><i class="legend-dot legend-pass"></i>及格率（%）</span>
      </div>
      <svg :viewBox="`0 0 ${W} ${H}`" role="img" aria-label="历年平均分与及格率趋势">
        <defs>
          <linearGradient id="avgArea" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stop-color="#d46211" stop-opacity="0.14" />
            <stop offset="100%" stop-color="#d46211" stop-opacity="0" />
          </linearGradient>
        </defs>
        <g v-for="value in grid" :key="value">
          <line :x1="PAD.left" :x2="W - PAD.right" :y1="yAt(value)" :y2="yAt(value)" class="grid-line" />
          <text :x="PAD.left - 11" :y="yAt(value) + 4" text-anchor="end" class="axis-text">{{ value }}</text>
        </g>
        <polygon
          v-if="items.length > 1"
          :points="`${PAD.left},${PAD.top + chartH} ${averagePoints} ${PAD.left + chartW},${PAD.top + chartH}`"
          fill="url(#avgArea)"
        />
        <polyline :points="averagePoints" fill="none" stroke="#d46211" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" />
        <polyline :points="passPoints" fill="none" stroke="#6f8298" stroke-width="2.5" stroke-dasharray="6 6" stroke-linecap="round" stroke-linejoin="round" />
        <g v-for="(item, index) in items" :key="item.semesterId">
          <line :x1="xAt(index)" :x2="xAt(index)" :y1="PAD.top" :y2="PAD.top + chartH" class="x-guide" />
          <circle :cx="xAt(index)" :cy="yAt(Number(item.averageScore))" r="5" fill="#fff" stroke="#d46211" stroke-width="3">
            <title>{{ item.semesterName }} 平均分 {{ Number(item.averageScore).toFixed(1) }}</title>
          </circle>
          <circle :cx="xAt(index)" :cy="yAt(Number(item.passRate))" r="4.5" fill="#fff" stroke="#6f8298" stroke-width="2.5">
            <title>{{ item.semesterName }} 及格率 {{ Number(item.passRate).toFixed(1) }}%</title>
          </circle>
          <text :x="xAt(index)" :y="yAt(Number(item.averageScore)) - 12" text-anchor="middle" class="value-label avg-label">
            {{ Number(item.averageScore).toFixed(1) }}
          </text>
          <text :x="xAt(index)" :y="H - 17" text-anchor="middle" class="axis-text x-label">{{ item.semesterCode }}</text>
          <text :x="xAt(index)" :y="H - 4" text-anchor="middle" class="count-label">{{ item.count }} 条成绩</text>
        </g>
      </svg>
    </template>
  </div>
</template>

<style scoped>
.trend-chart {
  width: 100%;
}

.trend-chart svg {
  display: block;
  width: 100%;
  height: auto;
  overflow: visible;
}

.chart-legend {
  display: flex;
  justify-content: flex-end;
  gap: 18px;
  margin-bottom: 2px;
  color: var(--muted);
  font-size: 11px;
}

.chart-legend span {
  display: inline-flex;
  align-items: center;
  gap: 6px;
}

.legend-dot {
  width: 16px;
  height: 3px;
  border-radius: 3px;
}

.legend-avg {
  background: #d46211;
}

.legend-pass {
  height: 0;
  border-top: 2px dashed #6f8298;
  background: transparent;
}

.grid-line {
  stroke: #e9edf3;
  stroke-width: 1;
}

.x-guide {
  stroke: #edf0f5;
  stroke-width: 1;
  stroke-dasharray: 3 6;
}

.axis-text {
  fill: #939f99;
  font-family: var(--font-sans);
  font-size: 11px;
}

.x-label {
  fill: #68766f;
  font-size: 11.5px;
}

.count-label {
  fill: #a0aaa5;
  font-family: var(--font-sans);
  font-size: 10px;
}

.value-label {
  font-family: var(--font-sans);
  font-size: 11px;
  font-weight: 600;
}

.avg-label {
  fill: #d46211;
}
</style>
