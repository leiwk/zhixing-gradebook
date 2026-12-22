<script setup lang="ts">
import { useRouter } from 'vue-router'
const router = useRouter()
</script>

<template>
  <div class="not-found">
    <div class="nf-mark">知</div>
    <div class="nf-code">404</div>
    <h1>这一页，不在课程表里。</h1>
    <p>你访问的页面不存在，或已被移动到其他位置。</p>
    <el-button type="primary" round @click="router.replace('/dashboard')">返回工作台</el-button>
  </div>
</template>

<style scoped>
.not-found {
  display: flex;
  min-height: 100vh;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 30px;
  background:
    radial-gradient(circle at 50% 42%, rgba(31, 106, 88, 0.11), transparent 22rem),
    var(--paper);
  text-align: center;
}

.nf-mark {
  display: grid;
  width: 54px;
  height: 54px;
  place-items: center;
  border-radius: 16px 16px 16px 5px;
  color: #f4e5c8;
  background: var(--ink);
  box-shadow: var(--shadow);
  font-family: var(--font-serif);
  font-size: 30px;
  font-weight: 700;
}

.nf-code {
  margin-top: 20px;
  color: var(--jade);
  font-family: var(--font-serif);
  font-size: clamp(80px, 16vw, 150px);
  font-weight: 700;
  letter-spacing: 0.06em;
  line-height: 1;
}

.not-found h1 {
  margin: 12px 0 10px;
  color: var(--ink);
  font-family: var(--font-serif);
  font-size: 27px;
}

.not-found p {
  margin: 0 0 24px;
  color: var(--muted);
  font-size: 13px;
}
</style>
