<template>
  <AppLayout title="知识库问答">
    <div class="chat-layout">
      <aside class="panel conversation-panel">
        <div class="panel-head">
          <div>
            <strong>会话记录</strong>
            <span>{{ conversations.length }} 条</span>
          </div>
          <el-button :icon="Plus" type="primary" @click="startNew">新建</el-button>
        </div>

        <el-empty v-if="conversations.length === 0" description="暂无历史会话" />
        <div v-else class="conversation-list">
          <div
            v-for="item in conversations"
            :key="item.id"
            class="conversation-item"
            :class="{ active: item.id === currentConversationId }"
          >
            <button class="conversation-title" @click="loadConversation(item.id)">
              <span>{{ item.title }}</span>
            </button>
            <el-button
              class="conversation-delete"
              :icon="Delete"
              text
              circle
              title="删除会话"
              @click.stop="removeConversation(item)"
            />
          </div>
        </div>
      </aside>

      <section class="panel chat-panel">
        <div class="chat-toolbar">
          <div>
            <strong>{{ currentConversationId ? '当前会话' : '新会话' }}</strong>
            <span>优先检索知识库片段，并展示可追溯引用</span>
          </div>
          <el-select v-model="selectedKnowledgeBaseId" clearable placeholder="全部知识库" style="width: 220px">
            <el-option v-for="kb in knowledgeBases" :key="kb.id" :label="kb.name" :value="kb.id" />
          </el-select>
        </div>

        <div class="messages">
          <div v-if="messages.length === 0" class="empty-state">
            <h2>开始一次商品知识问答</h2>
            <p>可以询问商品参数、颜色搭配、尺码推荐、洗涤养护、售后政策等问题。</p>
          </div>

          <div v-for="message in messages" :key="message.localId || message.id" class="message" :class="message.role">
            <div class="message-role">{{ message.role === 'user' ? '我' : 'AI 助手' }}</div>
            <div class="message-content">{{ message.content }}</div>

            <div v-if="message.citations?.length" class="citations">
              <div class="citation-title">引用片段</div>
              <el-collapse>
                <el-collapse-item
                  v-for="(citation, index) in message.citations"
                  :key="index"
                  :title="`${index + 1}. ${citation.source}`"
                >
                  <p>{{ citation.content }}</p>
                  <span class="muted">相关度：{{ formatScore(citation.score) }}</span>
                </el-collapse-item>
              </el-collapse>
            </div>
          </div>
        </div>

        <div class="ask-box">
          <el-input
            v-model="question"
            type="textarea"
            :rows="2"
            resize="none"
            placeholder="请输入问题，例如：这款衣服有什么颜色？售后政策是什么？"
            @keydown.ctrl.enter="ask"
          />
          <el-button :icon="Promotion" type="primary" :loading="asking" @click="ask">发送</el-button>
        </div>
      </section>
    </div>
  </AppLayout>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Delete, Plus, Promotion } from '@element-plus/icons-vue'
import AppLayout from '../components/AppLayout.vue'
import { askQuestion, deleteConversation as deleteConversationApi, getConversation, listConversations } from '../api/chat'
import { listKnowledgeBases } from '../api/knowledge'

const conversations = ref([])
const messages = ref([])
const knowledgeBases = ref([])
const currentConversationId = ref(null)
const selectedKnowledgeBaseId = ref(null)
const question = ref('')
const asking = ref(false)

const refreshConversations = async () => {
  const { data } = await listConversations()
  conversations.value = data
}

const loadConversation = async (id) => {
  const { data } = await getConversation(id)
  currentConversationId.value = data.id
  messages.value = data.messages
}

const startNew = () => {
  currentConversationId.value = null
  messages.value = []
}

const removeConversation = async (conversation) => {
  await ElMessageBox.confirm(`确认删除会话“${conversation.title}”？`, '删除会话', {
    type: 'warning',
    confirmButtonText: '删除',
    cancelButtonText: '取消'
  })
  await deleteConversationApi(conversation.id)
  if (currentConversationId.value === conversation.id) {
    startNew()
  }
  await refreshConversations()
  ElMessage.success('会话已删除')
}

const ask = async () => {
  const text = question.value.trim()
  if (!text) return

  asking.value = true
  messages.value.push({ localId: Date.now(), role: 'user', content: text })
  question.value = ''
  try {
    const { data } = await askQuestion({
      question: text,
      conversation_id: currentConversationId.value,
      knowledge_base_id: selectedKnowledgeBaseId.value,
      top_k: 3
    })
    currentConversationId.value = data.conversation_id
    messages.value.push({
      localId: Date.now() + 1,
      role: 'assistant',
      content: data.answer,
      citations: data.citations
    })
    await refreshConversations()
  } catch (error) {
    ElMessage.error(error.response?.data?.detail || '问答失败')
  } finally {
    asking.value = false
  }
}

const formatScore = (score) => {
  if (score === null || score === undefined) return '无'
  return Number(score).toFixed(3)
}

onMounted(async () => {
  await refreshConversations()
  const { data } = await listKnowledgeBases()
  knowledgeBases.value = data
})
</script>

<style scoped>
.chat-layout {
  height: calc(100vh - 108px);
  display: grid;
  grid-template-columns: 300px minmax(0, 1fr);
  gap: 18px;
}

.conversation-panel {
  padding: 16px;
  overflow: hidden;
  display: flex;
  flex-direction: column;
}

.conversation-list {
  margin-top: 14px;
  display: grid;
  gap: 8px;
  overflow: auto;
}

.conversation-item {
  min-height: 44px;
  display: grid;
  grid-template-columns: minmax(0, 1fr) 34px;
  align-items: center;
  gap: 6px;
  border: 1px solid #e5e7eb;
  border-radius: 6px;
  background: #ffffff;
}

.conversation-item.active {
  border-color: #2563eb;
  background: #eff6ff;
}

.conversation-title {
  min-width: 0;
  height: 42px;
  padding: 0 10px;
  color: #374151;
  text-align: left;
  background: transparent;
  border: 0;
  cursor: pointer;
}

.conversation-title span {
  display: block;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.conversation-delete {
  color: #9ca3af;
}

.conversation-delete:hover {
  color: #dc2626;
}

.chat-panel {
  min-width: 0;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.chat-toolbar {
  min-height: 64px;
  padding: 14px 18px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 14px;
  border-bottom: 1px solid #e5e7eb;
}

.chat-toolbar strong {
  display: block;
  margin-bottom: 4px;
}

.chat-toolbar span {
  color: #6b7280;
  font-size: 13px;
}

.messages {
  flex: 1;
  padding: 20px;
  overflow: auto;
  background: #f8fafc;
}

.empty-state {
  height: 100%;
  display: grid;
  place-content: center;
  text-align: center;
  color: #6b7280;
}

.empty-state h2 {
  margin: 0 0 8px;
  color: #111827;
  font-size: 22px;
}

.empty-state p {
  margin: 0;
}

.message {
  max-width: 880px;
  margin-bottom: 18px;
}

.message.user {
  margin-left: auto;
}

.message-role {
  margin-bottom: 6px;
  color: #6b7280;
  font-size: 13px;
}

.message-content {
  white-space: pre-wrap;
  padding: 12px 14px;
  color: #111827;
  background: #ffffff;
  border: 1px solid #e5e7eb;
  border-radius: 8px;
  line-height: 1.7;
}

.message.user .message-content {
  color: #ffffff;
  background: #2563eb;
  border-color: #2563eb;
}

.citations {
  margin-top: 10px;
  padding: 12px;
  background: #fffbeb;
  border: 1px solid #fde68a;
  border-radius: 8px;
}

.citation-title {
  margin-bottom: 8px;
  color: #111827;
  font-weight: 700;
}

.ask-box {
  padding: 14px;
  display: grid;
  grid-template-columns: minmax(0, 1fr) auto;
  gap: 10px;
  border-top: 1px solid #e5e7eb;
  background: #ffffff;
}

@media (max-width: 900px) {
  .chat-layout {
    height: auto;
    grid-template-columns: 1fr;
  }

  .conversation-panel {
    max-height: 320px;
  }

  .chat-toolbar,
  .ask-box {
    grid-template-columns: 1fr;
    flex-direction: column;
    align-items: stretch;
  }
}
</style>
