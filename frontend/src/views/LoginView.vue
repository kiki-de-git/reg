<template>
  <div class="auth-page">
    <section class="auth-brand">
      <div>
        <div class="auth-brand-badge">LangChain RAG Knowledge Base</div>
        <h1>电商企业知识库问答系统</h1>
        <p>面向商品资料、售后政策、尺码推荐和运营知识的统一检索增强问答平台。</p>
      </div>
      <p>管理员可维护知识库，普通用户可进行多会话问答并查看引用来源。</p>
    </section>

    <main class="auth-main">
      <div class="auth-box">
        <h2 class="auth-title">登录系统</h2>
        <p class="auth-subtitle">请输入账号密码进入工作台</p>
        <el-form :model="form" label-position="top" @submit.prevent="submit">
          <el-form-item label="用户名">
            <el-input v-model="form.username" autocomplete="username" />
          </el-form-item>
          <el-form-item label="密码">
            <el-input v-model="form.password" type="password" show-password autocomplete="current-password" />
          </el-form-item>
          <el-button type="primary" :loading="loading" style="width: 100%" @click="submit">登录</el-button>
        </el-form>
        <p class="auth-footer">
          没有账号？
          <router-link to="/register">注册账号</router-link>
        </p>
        <div class="auth-demo">管理员账号：admin / 123456</div>
      </div>
    </main>
  </div>
</template>

<script setup>
import { reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { useAuthStore } from '../stores/auth'

const router = useRouter()
const auth = useAuthStore()
const loading = ref(false)
const form = reactive({ username: 'admin', password: '123456' })

const submit = async () => {
  loading.value = true
  try {
    await auth.login(form)
    router.push('/chat')
  } catch (error) {
    if (!error.response) {
      ElMessage.error('无法连接后端服务，请确认 start.bat 已启动')
      return
    }
    ElMessage.error(error.response?.data?.detail || '登录失败，请检查账号密码')
  } finally {
    loading.value = false
  }
}
</script>
