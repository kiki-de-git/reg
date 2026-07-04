<template>
  <AppLayout title="修改密码">
    <section class="panel password-panel">
      <div class="panel-head password-head">
        <div>
          <strong>账号安全</strong>
          <span>定期更新密码可以降低账号泄露风险</span>
        </div>
      </div>

      <el-form :model="form" label-position="top">
        <el-form-item label="原密码">
          <el-input v-model="form.old_password" type="password" show-password autocomplete="current-password" />
        </el-form-item>
        <el-form-item label="新密码">
          <el-input v-model="form.new_password" type="password" show-password autocomplete="new-password" />
        </el-form-item>
        <el-button type="primary" :loading="loading" @click="submit">保存修改</el-button>
      </el-form>
    </section>
  </AppLayout>
</template>

<script setup>
import { reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'
import AppLayout from '../components/AppLayout.vue'
import { changePassword } from '../api/auth'

const loading = ref(false)
const form = reactive({ old_password: '', new_password: '' })

const submit = async () => {
  loading.value = true
  try {
    await changePassword(form)
    ElMessage.success('密码已修改')
    form.old_password = ''
    form.new_password = ''
  } catch (error) {
    ElMessage.error(error.response?.data?.detail || '修改失败')
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.password-panel {
  max-width: 520px;
  padding: 22px;
}

.password-head {
  margin-bottom: 18px;
}
</style>
