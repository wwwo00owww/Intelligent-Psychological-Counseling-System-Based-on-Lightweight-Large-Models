<template>
  <div class="chat-view">
    <div class="chat-container">
      <!-- 聊天历史 -->
      <div class="chat-history" ref="chatHistoryRef">
        <div v-for="(msg, index) in messages" :key="index" 
             :class="['message', msg.role]">
          <div class="avatar">
            <el-avatar :size="36">
              {{ msg.role === 'user' ? '👤' : '🤖' }}
            </el-avatar>
          </div>
          <div class="content">
            <div class="bubble">
              {{ msg.content }}
            </div>
            <div class="time">{{ msg.time }}</div>
          </div>
        </div>
      </div>
      
      <!-- 输入区域 -->
      <div class="input-area">
        <el-input
          v-model="inputMessage"
          type="textarea"
          :rows="3"
          placeholder="请倾诉你的感受或问题..."
          @keyup.enter.ctrl="sendMessage"
        />
        <div class="input-actions">
          <el-button type="primary" @click="sendMessage" :loading="loading">
            <el-icon><Promotion /></el-icon>
            发送
          </el-button>
          <el-button @click="clearChat">
            <el-icon><Delete /></el-icon>
            清空对话
          </el-button>
          <el-button type="warning" @click="showHelp = true">
            <el-icon><QuestionFilled /></el-icon>
            求助热线
          </el-button>
        </div>
      </div>
    </div>
    
    <!-- 侧边工具栏 -->
    <div class="sidebar-tools">
      <el-card class="tool-card">
        <template #header>
          <div class="card-header">
            <span>情绪识别</span>
          </div>
        </template>
        <div class="emotion-tags">
          <el-tag v-for="tag in emotionTags" :key="tag" 
                  :type="getTagType(tag)" class="emotion-tag">
            {{ tag }}
          </el-tag>
        </div>
      </el-card>
      
      <el-card class="tool-card">
        <template #header>
          <div class="card-header">
            <span>对话统计</span>
          </div>
        </template>
        <div class="stats">
          <div class="stat-item">
            <div class="stat-value">{{ messages.length }}</div>
            <div class="stat-label">对话轮数</div>
          </div>
          <div class="stat-item">
            <div class="stat-value">12:34</div>
            <div class="stat-label">对话时长</div>
          </div>
        </div>
      </el-card>
    </div>
    
    <!-- 求助热线对话框 -->
    <el-dialog v-model="showHelp" title="紧急求助" width="500px">
      <div class="help-content">
        <el-alert type="error" show-icon>
          如果你有自杀、自伤念头或处于危机中，请立即寻求专业帮助！
        </el-alert>
        <div class="hotline-list">
          <h4>心理援助热线：</h4>
          <el-divider />
          <div class="hotline-item">
            <div class="hotline-name">全国心理援助热线</div>
            <div class="hotline-number">
              <el-icon><Phone /></el-icon>
              400-161-9995
            </div>
          </div>
          <!-- 更多热线... -->
        </div>
      </div>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, nextTick } from 'vue'
import { Promotion, Delete, QuestionFilled, Phone } from '@element-plus/icons-vue'
import axios from 'axios'

interface Message {
  role: 'user' | 'assistant'
  content: string
  time: string
}

// 状态
const messages = ref<Message[]>([
  { role: 'assistant', content: '你好！我是心灵助手，一个AI心理咨询师。我在这里倾听你的感受，提供情感支持。今天有什么想和我聊聊的吗？', time: '10:00' }
])
const inputMessage = ref('')
const loading = ref(false)
const showHelp = ref(false)
const chatHistoryRef = ref<HTMLElement>()
const emotionTags = ref(['平静', '好奇', '开放'])

// 发送消息
const sendMessage = async () => {
  if (!inputMessage.value.trim() || loading.value) return
  
  const userMessage = inputMessage.value.trim()
  inputMessage.value = ''
  
  // 添加用户消息
  const userMsg: Message = {
    role: 'user',
    content: userMessage,
    time: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
  }
  messages.value.push(userMsg)
  
  // 滚动到底部
  scrollToBottom()
  
  // 发送到后端
  loading.value = true
  try {
    const response = await axios.post('http://localhost:8000/api/chat', {
      message: userMessage,
      session_id: 'test_session',
       history: formatHistoryForApi(messages.value)
      
    })
    
    // 添加AI回复
    const aiMsg: Message = {
      role: 'assistant',
      content: response.data.message,
      time: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
    }
    messages.value.push(aiMsg)
    
    // 更新情绪标签（模拟）
    emotionTags.value = ['共情', '支持', '专业']
    
  } catch (error) {
    console.error('发送消息失败:', error)
    messages.value.push({
      role: 'assistant',
      content: '抱歉，我暂时无法处理你的请求，请稍后再试。',
      time: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
    })
  } finally {
    loading.value = false
    scrollToBottom()
  }
}

// 清空对话
const clearChat = () => {
  messages.value = [
    { role: 'assistant', content: '对话已清空。我在这里，随时倾听你的感受。', time: '刚刚' }
  ]
  emotionTags.value = ['平静', '等待', '专注']
}

// 滚动到底部
const scrollToBottom = () => {
  nextTick(() => {
    if (chatHistoryRef.value) {
      chatHistoryRef.value.scrollTop = chatHistoryRef.value.scrollHeight
    }
  })
}
const formatHistoryForApi = (messages: Message[]): [string, string][] => {
  const history: [string, string][] = [];
  for (let i = 0; i < messages.length - 1; i += 2) {
    if (messages[i].role === 'user' && messages[i + 1].role === 'assistant') {
      history.push([messages[i].content, messages[i + 1].content]);
    }
  }
  return history;
};

// 标签类型
const getTagType = (tag: string) => {
  const typeMap: Record<string, string> = {
    '平静': 'info',
    '好奇': '',
    '开放': 'success',
    '共情': 'warning',
    '支持': 'success',
    '专业': '',
    '等待': 'info',
    '专注': ''
  }
  return typeMap[tag] || ''
}
</script>

<style scoped lang="scss">
.chat-view {
  display: flex;
  gap: 20px;
  height: calc(100vh - 120px);
}

.chat-container {
  flex: 3;
  display: flex;
  flex-direction: column;
  background: white;
  border-radius: 10px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);
  overflow: hidden;
}

.chat-history {
  flex: 1;
  padding: 20px;
  overflow-y: auto;
  background: #f8f9fa;
  
  .message {
    display: flex;
    margin-bottom: 20px;
    
    &.user {
      flex-direction: row-reverse;
      
      .content {
        align-items: flex-end;
      }
      
      .bubble {
        background: linear-gradient(135deg, #409EFF, #337ecc);
        color: white;
        border-radius: 18px 18px 4px 18px;
      }
    }
    
    &.assistant {
      .bubble {
        background: white;
        color: #303133;
        border: 1px solid #e4e7ed;
        border-radius: 18px 18px 18px 4px;
      }
    }
    
    .avatar {
      margin: 0 10px;
    }
    
    .content {
      max-width: 70%;
      display: flex;
      flex-direction: column;
    }
    
    .bubble {
      padding: 12px 16px;
      word-break: break-word;
      line-height: 1.5;
      box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
    }
    
    .time {
      font-size: 12px;
      color: #909399;
      margin-top: 4px;
    }
  }
}

.input-area {
  border-top: 1px solid #e4e7ed;
  padding: 15px;
  background: white;
  
  .input-actions {
    display: flex;
    justify-content: flex-end;
    gap: 10px;
    margin-top: 10px;
  }
}

.sidebar-tools {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 20px;
  
  .tool-card {
    :deep(.el-card__header) {
      background: #f5f7fa;
      padding: 12px 20px;
    }
    
    .card-header {
      font-weight: 600;
      color: #409EFF;
    }
  }
  
  .emotion-tags {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    
    .emotion-tag {
      margin: 2px;
    }
  }
  
  .stats {
    display: flex;
    justify-content: space-around;
    text-align: center;
    
    .stat-item {
      .stat-value {
        font-size: 24px;
        font-weight: bold;
        color: #409EFF;
      }
      
      .stat-label {
        font-size: 12px;
        color: #909399;
        margin-top: 4px;
      }
    }
  }
}

.help-content {
  .hotline-list {
    margin-top: 20px;
    
    .hotline-item {
      display: flex;
      justify-content: space-between;
      align-items: center;
      padding: 10px 0;
      
      .hotline-number {
        display: flex;
        align-items: center;
        gap: 5px;
        font-weight: bold;
        color: #f56c6c;
      }
    }
  }
}
</style>