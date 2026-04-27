<script setup lang="ts">
import { ref, nextTick } from 'vue'

interface Message {
  role: 'user' | 'assistant' | 'system'
  content: string
  isStreaming?: boolean
  citations?: any[]
}

const message = ref('')
const messages = ref<Message[]>([])
const loading = ref(false)
const chatArea = ref<HTMLElement>()
const currentSessionId = ref<string>('')
const showSidebar = ref(false)
const sessions = ref<{ id: string; title: string; lastMessage: string; time: string }[]>([
  { id: '1', title: '新对话 1', lastMessage: '你好！我是你的AI健康管家...', time: '刚刚' },
])

const suggestedQuestions = ref([
  '🍎 分析我的饮食',
  '🏃 今日运动建议',
  '😴 改善睡眠质量',
  '🌤️ 空气质量查询',
])

function createNewSession() {
  const newId = String(sessions.value.length + 1)
  const newSession = {
    id: newId,
    title: `新对话 ${newId}`,
    lastMessage: '',
    time: '刚刚',
  }
  sessions.value.unshift(newSession)
  currentSessionId.value = newId
  messages.value = []
  showSidebar.value = false
}

function switchSession(sessionId: string) {
  currentSessionId.value = sessionId
  messages.value = []
  showSidebar.value = false
}

function toggleSidebar() {
  showSidebar.value = !showSidebar.value
}

function scrollToBottom() {
  nextTick(() => {
    if (chatArea.value) {
      chatArea.value.scrollTop = chatArea.value.scrollHeight
    }
  })
}

async function sendMessage() {
  if (!message.value.trim() || loading.value) return

  // Add user message
  messages.value.push({ role: 'user', content: message.value })
  const userMsg = message.value
  message.value = ''
  loading.value = true
  scrollToBottom()

  try {
    // Create AI message placeholder for streaming
    const aiMessage: Message = {
      role: 'assistant',
      content: '',
      isStreaming: true,
    }
    messages.value.push(aiMessage)

    // Use streaming API
    await streamResponse(userMsg, aiMessage)

  } catch (e: any) {
    // Remove the empty AI message if error occurs
    messages.value.pop()
    messages.value.push({ role: 'assistant', content: `[错误] ${e.message}` })
  } finally {
    loading.value = false
    scrollToBottom()
  }
}

async function streamResponse(userMsg: string, aiMessage: Message) {
  const formData = new FormData()
  formData.append('message', userMsg)

  const res = await fetch('/api/chat/stream', {
    method: 'POST',
    body: formData,
  })

  if (!res.ok) {
    throw new Error(`HTTP ${res.status}`)
  }

  const reader = res.body?.getReader()
  if (!reader) {
    throw new Error('No response body')
  }

  const decoder = new TextDecoder()

  while (true) {
    const { done, value } = await reader.read()
    if (done) break

    const chunk = decoder.decode(value)
    const lines = chunk.split('\n')

    for (const line of lines) {
      if (line.startsWith('data:')) {
        try {
          const data = JSON.parse(line.slice(5))

          if (data.content) {
            aiMessage.content += data.content
            scrollToBottom()
          }

          if (data.citations) {
            aiMessage.citations = data.citations
          }

          if (data.done) {
            aiMessage.isStreaming = false
          }

          if (data.error) {
            throw new Error(data.error)
          }
        } catch (e) {
          // Ignore parse errors for incomplete chunks
        }
      }
    }
  }

  aiMessage.isStreaming = false
}
</script>

<template>
  <div class="home-view">
    <!-- Sidebar -->
    <aside class="sidebar" :class="{ open: showSidebar }">
      <div class="sidebar-header">
        <h3>会话历史</h3>
        <button class="new-chat-btn" @click="createNewSession">
          <span>+</span> 新对话
        </button>
      </div>
      <div class="session-list">
        <div
          v-for="session in sessions"
          :key="session.id"
          :class="['session-item', { active: currentSessionId === session.id }]"
          @click="switchSession(session.id)"
        >
          <div class="session-icon">💬</div>
          <div class="session-info">
            <div class="session-title">{{ session.title }}</div>
            <div class="session-preview">{{ session.lastMessage }}</div>
          </div>
          <div class="session-time">{{ session.time }}</div>
        </div>
      </div>
    </aside>

    <!-- Overlay for mobile -->
    <div v-if="showSidebar" class="sidebar-overlay" @click="toggleSidebar"></div>

    <!-- Header -->
    <header class="header">
      <div class="header-left">
        <button class="menu-btn" @click="toggleSidebar">
          <span></span>
          <span></span>
          <span></span>
        </button>
        <h1>🏥 AI健康管家</h1>
      </div>
      <nav class="nav">
        <router-link to="/">对话</router-link>
        <router-link to="/health">健康档案</router-link>
        <router-link to="/import">数据导入</router-link>
        <router-link to="/profile">个人设置</router-link>
      </nav>
    </header>

    <!-- Chat Area -->
    <main class="chat-area" ref="chatArea">
      <div v-if="messages.length === 0" class="empty-state">
        <div class="icon">💬</div>
        <h2>欢迎使用 AI 健康管家</h2>
        <p>我可以为您提供健康咨询、营养分析、运动建议等服务</p>
      </div>

      <div v-for="(msg, i) in messages" :key="i" :class="['message', msg.role]">
        <div class="bubble">
          {{ msg.content }}
          <span v-if="msg.isStreaming" class="typing-indicator">
            <span class="dot"></span>
            <span class="dot"></span>
            <span class="dot"></span>
          </span>
        </div>
        <div v-if="msg.citations && msg.citations.length > 0" class="citations">
          <small>📚 参考来源:</small>
          <ul>
            <li v-for="(cite, j) in msg.citations" :key="j">{{ cite }}</li>
          </ul>
        </div>
      </div>
    </main>

    <!-- Suggested Questions -->
    <div v-if="suggestedQuestions.length > 0 && messages.length === 0" class="suggested-questions">
      <p>推荐问题：</p>
      <div class="questions">
        <button
          v-for="(q, i) in suggestedQuestions"
          :key="i"
          @click="message = q; sendMessage()"
          class="question-btn"
        >
          {{ q }}
        </button>
      </div>
    </div>

    <!-- Input -->
    <footer class="input-area">
      <input
        v-model="message"
        placeholder="请输入您的健康问题..."
        @keyup.enter="sendMessage"
        :disabled="loading"
      />
      <button @click="sendMessage" :disabled="loading || !message.trim()">
        {{ loading ? '思考中...' : '发送' }}
      </button>
    </footer>
  </div>
</template>

<style scoped lang="scss">
.home-view {
  display: flex;
  flex-direction: column;
  height: 100vh;
  max-width: 1200px;
  margin: 0 auto;
  background: #fff;
  position: relative;
}

/* Sidebar */
.sidebar {
  position: fixed;
  left: 0;
  top: 0;
  width: 280px;
  height: 100vh;
  background: #f8f9fa;
  border-right: 1px solid #e9ecef;
  transform: translateX(-100%);
  transition: transform 0.3s ease;
  z-index: 1000;
  display: flex;
  flex-direction: column;
}

.sidebar.open {
  transform: translateX(0);
}

.sidebar-header {
  padding: 20px;
  border-bottom: 1px solid #e9ecef;
}

.sidebar-header h3 {
  margin: 0 0 12px 0;
  font-size: 16px;
  color: #333;
}

.new-chat-btn {
  width: 100%;
  padding: 10px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: #fff;
  border: none;
  border-radius: 8px;
  font-size: 14px;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
  transition: opacity 0.2s;
}

.new-chat-btn:hover {
  opacity: 0.9;
}

.new-chat-btn span {
  font-size: 18px;
  font-weight: 300;
}

.session-list {
  flex: 1;
  overflow-y: auto;
  padding: 8px;
}

.session-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px;
  border-radius: 8px;
  cursor: pointer;
  transition: background 0.2s;
  margin-bottom: 4px;
}

.session-item:hover {
  background: #e9ecef;
}

.session-item.active {
  background: #667eea20;
  border: 1px solid #667eea40;
}

.session-icon {
  font-size: 20px;
  width: 32px;
  height: 32px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #fff;
  border-radius: 8px;
  flex-shrink: 0;
}

.session-info {
  flex: 1;
  min-width: 0;
}

.session-title {
  font-size: 14px;
  font-weight: 500;
  color: #333;
  margin-bottom: 2px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.session-preview {
  font-size: 12px;
  color: #666;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.session-time {
  font-size: 11px;
  color: #999;
  flex-shrink: 0;
}

/* Overlay */
.sidebar-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  z-index: 999;
}

/* Adjust header for menu button */
.header-left {
  display: flex;
  align-items: center;
  gap: 16px;
}

.menu-btn {
  display: flex;
  flex-direction: column;
  gap: 4px;
  padding: 8px;
  background: rgba(255, 255, 255, 0.2);
  border: none;
  border-radius: 6px;
  cursor: pointer;
  transition: background 0.2s;
}

.menu-btn:hover {
  background: rgba(255, 255, 255, 0.3);
}

.menu-btn span {
  display: block;
  width: 18px;
  height: 2px;
  background: #fff;
  border-radius: 1px;
}

/* Adjust main content for sidebar */
.home-view {
  padding-left: 0;
}

@media (min-width: 1024px) {
  .home-view {
    padding-left: 280px;
  }

  .sidebar {
    transform: translateX(0);
  }

  .menu-btn {
    display: none;
  }

  .sidebar-overlay {
    display: none;
  }
}

.header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 12px 24px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: #fff;

  h1 {
    font-size: 20px;
    font-weight: 600;
  }

  .nav {
    display: flex;
    gap: 16px;

    a {
      color: rgba(255, 255, 255, 0.85);
      text-decoration: none;
      font-size: 14px;
      transition: color 0.2s;

      &:hover,
      &.router-link-active {
        color: #fff;
      }
    }
  }
}

.chat-area {
  flex: 1;
  overflow-y: auto;
  padding: 20px 24px;

  .empty-state {
    text-align: center;
    padding-top: 120px;
    color: #999;

    .icon {
      font-size: 48px;
      margin-bottom: 16px;
    }

    h2 {
      font-size: 22px;
      color: #333;
      margin-bottom: 8px;
    }

    p {
      font-size: 14px;
    }
  }

  .message {
    margin-bottom: 16px;
    display: flex;

    &.user {
      justify-content: flex-end;

      .bubble {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: #fff;
        border-radius: 16px 16px 4px 16px;
      }
    }

    &.assistant {
      justify-content: flex-start;

      .bubble {
        background: #f0f2f5;
        color: #333;
        border-radius: 16px 16px 16px 4px;
      }
    }

    .bubble {
      max-width: 70%;
      padding: 10px 16px;
      font-size: 14px;
      line-height: 1.6;
      word-break: break-word;

      .typing-indicator {
        display: inline-flex;
        gap: 3px;
        margin-left: 4px;

        .dot {
          width: 6px;
          height: 6px;
          background: #999;
          border-radius: 50%;
          animation: bounce 1.4s infinite ease-in-out both;

          &:nth-child(1) {
            animation-delay: -0.32s;
          }
          &:nth-child(2) {
            animation-delay: -0.16s;
          }
        }
      }

      @keyframes bounce {
        0%, 80%, 100% {
          transform: scale(0);
        }
        40% {
          transform: scale(1);
        }
      }
    }

    .citations {
      margin-top: 12px;
      padding: 8px 12px;
      background: rgba(102, 126, 234, 0.1);
      border-radius: 8px;
      font-size: 12px;
      color: #666;

      small {
        display: block;
        margin-bottom: 4px;
        font-weight: 500;
        color: #667eea;
      }

      ul {
        margin: 0;
        padding-left: 16px;

        li {
          margin: 2px 0;
        }
      }
    }
  }
}

.suggested-questions {
  padding: 12px 24px;
  border-top: 1px solid #eee;
  background: #f9f9f9;

  p {
    margin: 0 0 8px;
    font-size: 12px;
    color: #999;
  }

  .questions {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
  }

  .question-btn {
    padding: 6px 12px;
    background: #fff;
    border: 1px solid #ddd;
    border-radius: 16px;
    font-size: 13px;
    color: #666;
    cursor: pointer;
    transition: all 0.2s;

    &:hover {
      border-color: #667eea;
      color: #667eea;
    }
  }
}

.input-area {
  display: flex;
  gap: 12px;
  padding: 16px 24px;
  border-top: 1px solid #eee;
  background: #fff;

  input {
    flex: 1;
    padding: 10px 16px;
    border: 1px solid #ddd;
    border-radius: 8px;
    font-size: 14px;
    outline: none;
    transition: border-color 0.2s;

    &:focus {
      border-color: #667eea;
    }
  }

  button {
    padding: 10px 24px;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: #fff;
    border: none;
    border-radius: 8px;
    font-size: 14px;
    cursor: pointer;
    transition: opacity 0.2s;

    &:hover:not(:disabled) {
      opacity: 0.9;
    }

    &:disabled {
      opacity: 0.5;
      cursor: not-allowed;
    }
  }
}
</style>
