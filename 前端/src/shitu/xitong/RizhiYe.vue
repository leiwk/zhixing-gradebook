<script setup lang="ts">
import { onMounted, reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { Refresh, Search } from '@element-plus/icons-vue'
import PageHeader from '../../zujian/YemianBiaoti.vue'
import { http, errorMessage } from '../../jiekou/Qingqiu'
import type { LogItem, PageResult } from '../../Leixing'
import { ACTION_LABELS, LOG_MODULES, ROLE_LABELS } from '../../gongju/Changliang'
import { formatDateTime } from '../../gongju/Geshihua'

const items = ref<LogItem[]>([])
const total = ref(0)
const page = ref(1)
const size = ref(15)
const loading = ref(false)
const filters = reactive({ keyword: '', module: '' })

onMounted(load)

async function load() {
  loading.value = true
  try {
    const result = await http.get<PageResult<LogItem>>('/logs', {
      keyword: filters.keyword.trim(), module: filters.module, page: page.value, size: size.value,
    })
    items.value = result.items
    total.value = result.total
  } catch (error) {
    ElMessage.error(errorMessage(error))
  } finally {
    loading.value = false
  }
}

function applyFilters() {
  page.value = 1
  load()
}

function actionText(code: string): string {
  return ACTION_LABELS[code] || code
}

function moduleClass(module: string): string {
  if (module === '成绩管理') return 'module-grade'
  if (module === '教学班') return 'module-offering'
  if (module === '认证') return 'module-auth'
  if (module === '系统管理') return 'module-system'
  return ''
}

function handleSizeChange(value: number) {
  size.value = value
  page.value = 1
  load()
}
</script>

<template>
  <div class="page">
    <PageHeader
      eyebrow="AUDIT TRAIL"
      title="操作日志"
      subtitle="记录登录、成绩流转、教学班调整与基础数据维护等关键操作，便于教务追溯与责任界定。日志由服务端自动生成，不提供修改与删除入口。"
    >
      <template #actions>
        <el-button round :icon="Refresh" :loading="loading" @click="load">刷新日志</el-button>
      </template>
    </PageHeader>

    <section class="filter-bar">
      <el-input v-model="filters.keyword" class="filter-keyword" placeholder="搜索操作人、动作或详情关键词" clearable :prefix-icon="Search" @keyup.enter="applyFilters" @clear="applyFilters" />
      <el-select v-model="filters.module" placeholder="全部模块" clearable @change="applyFilters">
        <el-option v-for="item in LOG_MODULES" :key="item" :label="item" :value="item" />
      </el-select>
      <el-button :icon="Refresh" :loading="loading" @click="applyFilters">查询</el-button>
      <span class="filter-spacer" />
      <span class="table-count">共 {{ total }} 条记录</span>
    </section>

    <section class="table-card">
      <div class="table-wrap">
        <el-table v-loading="loading" :data="items" style="width: 100%">
          <el-table-column label="时间" width="150">
            <template #default="{ row }"><span class="log-time">{{ formatDateTime(row.createdAt) }}</span></template>
          </el-table-column>
          <el-table-column label="操作人" min-width="138">
            <template #default="{ row }">
              <div class="cell-main">{{ row.username || 'system' }}</div>
              <div class="cell-sub">{{ ROLE_LABELS[row.role] || row.role || '系统' }}</div>
            </template>
          </el-table-column>
          <el-table-column label="模块" width="100">
            <template #default="{ row }"><span class="log-module" :class="moduleClass(row.module)">{{ row.module }}</span></template>
          </el-table-column>
          <el-table-column label="动作" width="150">
            <template #default="{ row }">
              <div class="cell-main">{{ actionText(row.action) }}</div>
              <div class="cell-sub mono">{{ row.action }}</div>
            </template>
          </el-table-column>
          <el-table-column label="操作详情" min-width="310" prop="detail" />
          <el-table-column label="来源 IP" width="125">
            <template #default="{ row }"><span class="mono log-ip">{{ row.ip || '—' }}</span></template>
          </el-table-column>
          <template #empty><div class="empty-block"><p>没有找到符合条件的操作记录</p></div></template>
        </el-table>
      </div>
      <div class="pager-row">
        <span>共 {{ total }} 条日志 · 第 {{ page }} 页</span>
        <el-pagination
          v-model:current-page="page"
          v-model:page-size="size"
          background
          layout="sizes, prev, pager, next"
          :page-sizes="[15, 30, 50]"
          :total="total"
          @current-change="load"
          @size-change="handleSizeChange"
        />
      </div>
    </section>
  </div>
</template>

<style scoped>
.log-time {
  color: var(--text-2);
  font-size: 12px;
  white-space: nowrap;
}

.log-module {
  padding: 4px 9px;
  border-radius: 7px;
  color: #576b64;
  background: #eff2ef;
  font-size: 11px;
  white-space: nowrap;
}

.module-grade { color: #236653; background: #e5f2ed; }
.module-offering { color: #3e658a; background: #eaf1f8; }
.module-auth { color: #8d6527; background: #faf1e1; }
.module-system { color: #805778; background: #f4edf3; }

.log-ip {
  color: var(--muted);
  font-size: 11px;
  white-space: nowrap;
}
</style>
