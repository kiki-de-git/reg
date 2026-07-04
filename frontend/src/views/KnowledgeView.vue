<template>
  <AppLayout title="知识库管理">
    <div class="knowledge-grid">
      <section class="panel manage-panel">
        <div class="section-head">
          <strong>知识库</strong>
          <el-button type="primary" @click="createDialogVisible = true">新增</el-button>
        </div>

        <el-table
          :data="knowledgeBases"
          stripe
          highlight-current-row
          empty-text="暂无知识库"
          @row-click="selectKnowledgeBase"
        >
          <el-table-column prop="name" label="名称" min-width="150" />
          <el-table-column label="文档数" width="90" align="center">
            <template #default="{ row }">
              {{ row.documents?.length || 0 }}
            </template>
          </el-table-column>
          <el-table-column label="操作" width="90">
            <template #default="{ row }">
              <el-button text type="danger" @click.stop="removeKnowledgeBase(row.id)">删除</el-button>
            </template>
          </el-table-column>
        </el-table>
      </section>

      <section class="panel manage-panel">
        <div class="section-head">
          <strong>{{ selectedKnowledgeBase?.name || '请选择知识库' }}</strong>
          <el-upload
            v-if="selectedKnowledgeBase"
            :auto-upload="false"
            :show-file-list="false"
            :on-change="handleFileChange"
            accept=".txt,.md,.pdf,.docx,.csv,.xlsx,.xls"
          >
            <el-button type="primary" :loading="uploading">导入文件</el-button>
          </el-upload>
        </div>

        <el-empty
          v-if="!selectedKnowledgeBase"
          description="请先在左侧选择或新增一个知识库"
        />
        <el-table v-else :data="documents" stripe empty-text="暂无文档，请点击右上角导入文件">
          <el-table-column prop="original_filename" label="文件名" min-width="180" />
          <el-table-column label="状态" width="110" align="center">
            <template #default="{ row }">
              <el-tag :type="statusType(row.status)" effect="plain">
                {{ statusText(row.status) }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="chunk_count" label="切片数" width="90" align="center" />
          <el-table-column label="操作" width="100">
            <template #default="{ row }">
              <el-button text @click="loadChunks(row.id)">查看切片</el-button>
            </template>
          </el-table-column>
        </el-table>
      </section>
    </div>

    <section class="panel chunks-panel">
      <strong>文档切片</strong>
      <el-empty v-if="chunks.length === 0" description="暂无切片" />
      <div v-for="chunk in chunks" :key="chunk.id" class="chunk-item">
        <div class="muted">{{ chunk.source }} · #{{ chunk.id }}</div>
        <p>{{ chunk.content }}</p>
      </div>
    </section>

    <el-dialog v-model="createDialogVisible" title="新增知识库" width="420px">
      <el-form :model="createForm" label-position="top">
        <el-form-item label="名称">
          <el-input v-model="createForm.name" placeholder="例如：商城商品资料库" />
        </el-form-item>
        <el-form-item label="描述">
          <el-input v-model="createForm.description" type="textarea" placeholder="可填写知识库用途" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="createDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="creating" @click="submitCreate">保存</el-button>
      </template>
    </el-dialog>
  </AppLayout>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import AppLayout from '../components/AppLayout.vue'
import {
  createKnowledgeBase,
  deleteKnowledgeBase,
  listDocumentChunks,
  listDocuments,
  listKnowledgeBases,
  uploadDocument
} from '../api/knowledge'

const knowledgeBases = ref([])
const selectedKnowledgeBase = ref(null)
const documents = ref([])
const chunks = ref([])
const createDialogVisible = ref(false)
const creating = ref(false)
const uploading = ref(false)
const createForm = reactive({ name: '', description: '' })

const refreshKnowledgeBases = async () => {
  const { data } = await listKnowledgeBases()
  knowledgeBases.value = data
}

const selectKnowledgeBase = async (row) => {
  selectedKnowledgeBase.value = row
  chunks.value = []
  const { data } = await listDocuments(row.id)
  documents.value = data
}

const submitCreate = async () => {
  if (!createForm.name.trim()) {
    ElMessage.warning('请填写知识库名称')
    return
  }

  try {
    creating.value = true
    await createKnowledgeBase({
      name: createForm.name.trim(),
      description: createForm.description.trim()
    })
    ElMessage.success('知识库已创建')
    createDialogVisible.value = false
    createForm.name = ''
    createForm.description = ''
    await refreshKnowledgeBases()
  } catch (error) {
    ElMessage.error(error.response?.data?.detail || '创建失败')
  } finally {
    creating.value = false
  }
}

const removeKnowledgeBase = async (id) => {
  await ElMessageBox.confirm('确认删除该知识库？', '提示', { type: 'warning' })
  await deleteKnowledgeBase(id)
  ElMessage.success('已删除')
  selectedKnowledgeBase.value = null
  documents.value = []
  chunks.value = []
  await refreshKnowledgeBases()
}

const handleFileChange = async (uploadFile) => {
  if (!selectedKnowledgeBase.value || !uploadFile.raw) return

  try {
    uploading.value = true
    await uploadDocument(selectedKnowledgeBase.value.id, uploadFile.raw)
    ElMessage.success('文件已导入并完成处理')
    await selectKnowledgeBase(selectedKnowledgeBase.value)
  } catch (error) {
    ElMessage.error(error.response?.data?.detail || '导入失败')
  } finally {
    uploading.value = false
  }
}

const loadChunks = async (documentId) => {
  const { data } = await listDocumentChunks(documentId)
  chunks.value = data
}

const statusText = (status) => {
  const textMap = {
    pending: '等待中',
    processing: '处理中',
    ready: '已完成',
    failed: '失败'
  }
  return textMap[status] || status
}

const statusType = (status) => {
  const typeMap = {
    ready: 'success',
    failed: 'danger',
    processing: 'warning',
    pending: 'info'
  }
  return typeMap[status] || 'info'
}

onMounted(refreshKnowledgeBases)
</script>

<style scoped>
.knowledge-grid {
  display: grid;
  grid-template-columns: 0.9fr 1.2fr;
  gap: 16px;
}

.manage-panel {
  padding: 16px;
}

.section-head {
  min-height: 36px;
  margin-bottom: 14px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
}

.chunks-panel {
  margin-top: 16px;
  padding: 16px;
}

.chunk-item {
  margin-top: 12px;
  padding: 12px;
  background: #f9fafb;
  border: 1px solid #e5e7eb;
  border-radius: 8px;
}

.chunk-item p {
  white-space: pre-wrap;
  line-height: 1.65;
}

@media (max-width: 900px) {
  .knowledge-grid {
    grid-template-columns: 1fr;
  }
}
</style>
