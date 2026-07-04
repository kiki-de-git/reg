<template>
  <div class="page-shell">
    <aside class="side-nav">
      <div class="brand-block">
        <div class="brand-mark">RAG</div>
        <div>
          <div class="brand">电商知识库</div>
          <div class="brand-subtitle">Enterprise QA</div>
        </div>
      </div>

      <el-menu
        :default-active="$route.path"
        background-color="transparent"
        text-color="#9ca3af"
        active-text-color="#ffffff"
        router
      >
        <el-menu-item index="/chat">
          <el-icon><ChatDotRound /></el-icon>
          <span>知识库问答</span>
        </el-menu-item>
        <el-menu-item v-if="auth.isAdmin" index="/knowledge">
          <el-icon><FolderOpened /></el-icon>
          <span>知识库管理</span>
        </el-menu-item>
        <el-menu-item index="/password">
          <el-icon><Lock /></el-icon>
          <span>修改密码</span>
        </el-menu-item>
      </el-menu>
    </aside>

    <section class="main-area">
      <header class="topbar">
        <div>
          <h1>{{ title }}</h1>
          <p>基于 LangChain 与阿里云百炼的企业级知识库问答系统</p>
        </div>
        <div class="topbar-actions">
          <span class="user-chip">{{ auth.user?.username }} · {{ roleText }}</span>
          <el-button :icon="SwitchButton" plain @click="logout">退出</el-button>
        </div>
      </header>

      <main class="content">
        <slot />
      </main>
    </section>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useRouter } from 'vue-router'
import { ChatDotRound, FolderOpened, Lock, SwitchButton } from '@element-plus/icons-vue'
import { useAuthStore } from '../stores/auth'

defineProps({
  title: {
    type: String,
    default: '系统'
  }
})

const router = useRouter()
const auth = useAuthStore()

const roleText = computed(() => (auth.user?.role === 'admin' ? '管理员' : '普通用户'))

const logout = () => {
  auth.logout()
  router.push('/login')
}
</script>
