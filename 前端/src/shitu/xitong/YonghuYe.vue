<script setup lang="ts">
import { onMounted, reactive, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { CopyDocument, Plus, Refresh, Search } from '@element-plus/icons-vue'
import PageHeader from '../../zujian/YemianBiaoti.vue'
import StatusTag from '../../zujian/ZhuangtaiBiaoqian.vue'
import { http, errorMessage } from '../../jiekou/Qingqiu'
import { useAuthStore } from '../../zhuangtai/DengluZhuangtai'
import type { CreateStaffResult, PageResult, ResetPasswordView, Role, UserView } from '../../Leixing'
import { ROLE_LABELS } from '../../gongju/Changliang'
import { formatDateTime } from '../../gongju/Geshihua'

const auth = useAuthStore()
const items = ref<UserView[]>([])
const total = ref(0)
const page = ref(1)
const size = ref(10)
const loading = ref(false)
const filters = reactive({ keyword: '', role: '' })

const createVisible = ref(false)
const creating = ref(false)
const staffForm = reactive({ username: '', displayName: '', role: 'ACADEMIC' as 'ADMIN' | 'ACADEMIC' })

const secretVisible = ref(false)
const secretTitle = ref('初始密码')
const secretUsername = ref('')
const secretValue = ref('')

onMounted(load)

async function load() {
  loading.value = true
  try {
    const result = await http.get<PageResult<UserView>>('/users', {
      keyword: filters.keyword.trim(), role: filters.role, page: page.value, size: size.value,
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

function openCreate() {
  Object.assign(staffForm, { username: '', displayName: '', role: 'ACADEMIC' })
  createVisible.value = true
}

async function createStaff() {
  if (!staffForm.username.trim() || !staffForm.displayName.trim()) {
    ElMessage.warning('请填写登录账号和姓名')
    return
  }
  if (!/^[A-Za-z0-9_]{3,30}$/.test(staffForm.username.trim())) {
    ElMessage.warning('账号需为 3-30 位字母、数字或下划线')
    return
  }
  creating.value = true
  try {
    const result = await http.post<CreateStaffResult>('/users', {
      username: staffForm.username.trim(), displayName: staffForm.displayName.trim(), role: staffForm.role,
    })
    createVisible.value = false
    showSecret('管理账号已创建', result.user.username, result.temporaryPassword)
    await load()
  } catch (error) {
    ElMessage.error(errorMessage(error))
  } finally {
    creating.value = false
  }
}

function showSecret(title: string, username: string, password: string) {
  secretTitle.value = title
  secretUsername.value = username
  secretValue.value = password
  secretVisible.value = true
}

async function copySecret() {
  try {
    await navigator.clipboard.writeText(secretValue.value)
    ElMessage.success('临时密码已复制到剪贴板')
  } catch {
    ElMessage.warning('当前浏览器不允许自动复制，请手动选择密码文本复制')
  }
}

async function resetPassword(row: UserView) {
  try {
    await ElMessageBox.confirm(`确定重置「${row.displayName}（${row.username}）」的登录密码吗？重置后旧密码立即失效。`, '重置密码', {
      confirmButtonText: '确认重置', cancelButtonText: '取消', type: 'warning',
    })
    const result = await http.post<ResetPasswordView>(`/users/${row.id}/reset-password`)
    showSecret('密码已重置', row.username, result.temporaryPassword)
    await load()
  } catch (error) {
    if (error !== 'cancel' && error !== 'close') ElMessage.error(errorMessage(error))
  }
}

async function toggleStatus(row: UserView) {
  const next = row.status === 'ACTIVE' ? 'DISABLED' : 'ACTIVE'
  try {
    await ElMessageBox.confirm(
      `确定${next === 'ACTIVE' ? '启用' : '停用'}账号「${row.displayName}（${row.username}）」吗？`,
      `${next === 'ACTIVE' ? '启用' : '停用'}账号`,
      { confirmButtonText: '确认', cancelButtonText: '取消', type: 'warning' },
    )
    await http.put(`/users/${row.id}/status`, { status: next })
    ElMessage.success(next === 'ACTIVE' ? '账号已启用' : '账号已停用')
    await load()
  } catch (error) {
    if (error !== 'cancel' && error !== 'close') ElMessage.error(errorMessage(error))
  }
}

function relationText(row: UserView): string {
  if (row.studentId) return `学生档案 #${row.studentId}`
  if (row.teacherId) return `教师档案 #${row.teacherId}`
  return '管理人员账号'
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
      eyebrow="ACCESS CONTROL"
      title="用户管理"
      subtitle="管理全部系统登录账号。教师与学生账号由基础数据档案自动生成并保持同步；管理员与教务账号可在此新增、停用或重置密码。"
    >
      <template #actions>
        <el-button type="primary" round :icon="Plus" @click="openCreate">新增管理账号</el-button>
      </template>
    </PageHeader>

    <section class="filter-bar">
      <el-input v-model="filters.keyword" class="filter-keyword" placeholder="搜索登录账号或姓名" clearable :prefix-icon="Search" @keyup.enter="applyFilters" @clear="applyFilters" />
      <el-select v-model="filters.role" placeholder="全部角色" clearable @change="applyFilters">
        <el-option v-for="(label, value) in ROLE_LABELS" :key="value" :label="String(label)" :value="String(value)" />
      </el-select>
      <el-button :icon="Refresh" :loading="loading" @click="applyFilters">查询</el-button>
      <span class="filter-spacer" />
      <span class="table-count">共 {{ total }} 个账号</span>
    </section>

    <section class="table-card">
      <div class="table-wrap">
        <el-table v-loading="loading" :data="items" style="width: 100%">
          <el-table-column label="账号" min-width="185">
            <template #default="{ row }">
              <div class="cell-main">
                <span class="mono">{{ row.username }}</span>
                <span v-if="row.id === auth.profile?.id" class="self-badge">当前登录</span>
              </div>
              <div class="cell-sub">{{ row.displayName }}</div>
            </template>
          </el-table-column>
          <el-table-column label="角色" width="120">
            <template #default="{ row }"><span class="role-pill">{{ ROLE_LABELS[row.role] || row.role }}</span></template>
          </el-table-column>
          <el-table-column label="关联档案" min-width="130">
            <template #default="{ row }"><span class="muted">{{ relationText(row) }}</span></template>
          </el-table-column>
          <el-table-column label="账号状态" width="105">
            <template #default="{ row }"><StatusTag :status="row.status" kind="user" /></template>
          </el-table-column>
          <el-table-column label="最近登录" min-width="150">
            <template #default="{ row }">{{ formatDateTime(row.lastLoginAt) }}</template>
          </el-table-column>
          <el-table-column label="操作" width="215" fixed="right">
            <template #default="{ row }">
              <div class="table-actions">
                <el-button link type="primary" @click="resetPassword(row)">重置密码</el-button>
                <el-button
                  link
                  :type="row.status === 'ACTIVE' ? 'danger' : 'success'"
                  :disabled="row.id === auth.profile?.id"
                  @click="toggleStatus(row)"
                >
                  {{ row.status === 'ACTIVE' ? '停用' : '启用' }}
                </el-button>
              </div>
            </template>
          </el-table-column>
          <template #empty><div class="empty-block"><p>没有找到符合条件的账号</p></div></template>
        </el-table>
      </div>
      <div class="pager-row">
        <span>共 {{ total }} 个账号 · 第 {{ page }} 页</span>
        <el-pagination
          v-model:current-page="page"
          v-model:page-size="size"
          background
          layout="sizes, prev, pager, next"
          :page-sizes="[10, 20, 50]"
          :total="total"
          @current-change="load"
          @size-change="handleSizeChange"
        />
      </div>
    </section>

    <el-dialog v-model="createVisible" title="新增管理账号" width="500px" :close-on-click-modal="false">
      <div class="form-hint">此处仅支持创建管理员或教务人员账号。系统将自动生成一次性临时密码并在保存后展示一次。</div>
      <el-form label-position="top" @submit.prevent="createStaff">
        <el-form-item label="登录账号" required><el-input v-model="staffForm.username" maxlength="30" placeholder="3-30 位字母、数字或下划线" /></el-form-item>
        <el-form-item label="姓名 / 显示名称" required><el-input v-model="staffForm.displayName" maxlength="40" placeholder="例如：教务处·李老师" /></el-form-item>
        <el-form-item label="账号角色" required>
          <el-radio-group v-model="staffForm.role">
            <el-radio value="ACADEMIC">教务人员</el-radio>
            <el-radio value="ADMIN">系统管理员</el-radio>
          </el-radio-group>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="createVisible = false">取消</el-button>
        <el-button type="primary" :loading="creating" @click="createStaff">创建账号</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="secretVisible" :title="secretTitle" width="480px" :close-on-click-modal="false">
      <p class="form-hint warn">临时密码只在此处展示一次。关闭窗口后无法再次查看，请立即复制并通过可靠方式转交账号使用人。</p>
      <div class="secret-user">{{ secretUsername }}</div>
      <div class="dialog-password-box">{{ secretValue }}</div>
      <template #footer>
        <el-button @click="secretVisible = false">我已保存，关闭</el-button>
        <el-button type="primary" :icon="CopyDocument" @click="copySecret">复制临时密码</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<style scoped>
.self-badge {
  display: inline-block;
  margin-left: 6px;
  padding: 1px 6px;
  border-radius: 5px;
  color: #2b6a58;
  background: #e5f2ed;
  font-family: var(--font-sans);
  font-size: 10px;
  font-weight: 500;
}

.secret-user {
  margin: 3px 0 7px;
  color: var(--muted);
  font-size: 12px;
  text-align: center;
}
</style>
