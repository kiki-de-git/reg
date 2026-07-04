<template>
  <div class="auth-page">
    <section class="auth-brand">
      <div>
        <div class="auth-brand-badge">User Registration</div>
        <h1>创建问答用户账号</h1>
        <p>注册后可独立管理自己的历史会话，不同用户之间的对话记录互不影响。</p>
      </div>
      <p>知识库管理功能仅管理员可见，普通用户默认进入知识库问答工作台。</p>
    </section>

    <main class="auth-main">
      <div class="auth-box">
        <h2 class="auth-title">注册账号</h2>
        <p class="auth-subtitle">设置用户名和密码后即可登录</p>
        <el-form :model="form" label-position="top">
          <el-form-item label="用户名">
            <el-input v-model="form.username" />
          </el-form-item>
          <el-form-item label="密码">
            <el-input v-model="form.password" type="password" show-password />
          </el-form-item>
          <el-button type="primary" :loading="loading" style="width: 100%" @click="submit">注册</el-button>
        </el-form>
        <p class="auth-footer">
          已有账号？
          <router-link to="/login">返回登录</router-link>
        </p>
      </div>
    </main>
  </div>
</template>

<script setup>
import { reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { register } from '../api/auth'

const router = useRouter()
const loading = ref(false)
const form = reactive({ username: '', password: '' })

const submit = async () => {
  loading.value = true
  try {
    await register(form)
    ElMessage.success('注册成功，请登录')
    router.push('/login')
  } catch (error) {
    ElMessage.error(error.response?.data?.detail || '注册失败')
  } finally {
    loading.value = false
  }
}
</script>
