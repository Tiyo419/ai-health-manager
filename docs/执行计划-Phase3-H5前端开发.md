# Phase 3 执行计划: H5前端开发

## 概述
- **阶段目标**: 实现H5前端应用，包括聊天对话、健康档案、数据导入等页面
- **时间预估**: 2周 (10个工作日)
- **依赖条件**: 后端API已完成 (Phase 1-2)

---

## Week 6: 前端基础与聊天页面

### Day 1-2: 前端项目初始化

#### 任务6.1: 项目搭建
**目录**: `ai-health-manager-frontend/`

**技术栈**:
- Vue 3 (Composition API)
- TypeScript
- Vite (构建工具)
- Element Plus (UI组件库)
- Pinia (状态管理)
- Vue Router 4 (路由)
- Axios (HTTP客户端)
- ECharts (图表)

**项目结构**:
```
ai-health-manager-frontend/
├── public/                 # 静态资源
├── src/
│   ├── api/               # API接口封装
│   │   ├── chat.ts
│   │   ├── health.ts
│   │   ├── nutrition.ts
│   │   └── auth.ts
│   ├── assets/            # 图片、样式
│   │   ├── images/
│   │   └── styles/
│   ├── components/        # 公共组件
│   │   ├── ChatMessage/
│   │   ├── HealthCard/
│   │   ├── DataChart/
│   │   └── FileUpload/
│   ├── composables/       # 组合式函数
│   │   ├── useChat.ts
│   │   ├── useHealth.ts
│   │   └── useAuth.ts
│   ├── layouts/           # 布局组件
│   │   ├── MainLayout.vue
│   │   └── AuthLayout.vue
│   ├── router/            # 路由配置
│   │   └── index.ts
│   ├── stores/            # Pinia状态管理
│   │   ├── user.ts
│   │   ├── chat.ts
│   │   └── health.ts
│   ├── utils/             # 工具函数
│   │   ├── request.ts     # Axios封装
│   │   ├── storage.ts     # 本地存储
│   │   └── format.ts      # 格式化
│   ├── views/             # 页面组件
│   │   ├── chat/
│   │   ├── health/
│   │   ├── profile/
│   │   └── auth/
│   ├── App.vue
│   ├── main.ts
│   └── env.d.ts
├── .env                   # 环境变量
├── .env.production
├── index.html
├── package.json
├── tsconfig.json
├── vite.config.ts
└── README.md
```

**初始化命令**:
```bash
# 创建项目
npm create vue@latest ai-health-manager-frontend
cd ai-health-manager-frontend

# 安装依赖
npm install
npm install element-plus pinia vue-router axios echarts
npm install -D sass

# 安装TypeScript类型
npm install -D @types/node
```

**验证标准**:
- [ ] 项目能正常启动
- [ ] TypeScript编译无错误
- [ ] 热更新正常工作
- [ ] 页面能正常显示

---

### Day 3-5: 聊天对话页面

#### 任务6.2: 聊天页面实现
**文件**: `src/views/chat/ChatView.vue`, `src/components/ChatMessage/`

**功能要求**:
1. 消息列表展示 (用户消息、AI回复)
2. 消息输入框 (支持多行、快捷键发送)
3. 图片上传按钮
4. 推荐问题展示
5. 流式响应显示 (打字机效果)
6. 会话历史侧边栏
7. 新会话按钮

**UI组件**:
```vue
<!-- ChatView.vue 结构 -->
<template>
  <div class="chat-container">
    <!-- 侧边栏: 会话历史 -->
    <ChatSidebar
      :sessions="sessions"
      :current-id="currentSessionId"
      @select="switchSession"
      @new="createNewSession"
    />
    
    <!-- 主聊天区域 -->
    <div class="chat-main">
      <!-- 消息列表 -->
      <div class="message-list" ref="messageList">
        <ChatMessage
          v-for="msg in messages"
          :key="msg.id"
          :type="msg.type"
          :content="msg.content"
          :timestamp="msg.timestamp"
          :attachments="msg.attachments"
          :citations="msg.citations"
        />
        <LoadingIndicator v-if="isLoading" />
      </div>
      
      <!-- 推荐问题 -->
      <SuggestedQuestions
        v-if="showSuggestions"
        :questions="suggestedQuestions"
        @select="sendMessage"
      />
      
      <!-- 输入区域 -->
      <ChatInput
        v-model="inputMessage"
        :disabled="isLoading"
        @send="sendMessage"
        @upload="handleImageUpload"
      />
    </div>
  </div>
</template>
```

**核心逻辑** (composable):
```typescript
// src/composables/useChat.ts
import { ref, computed } from 'vue'
import { useChatStore } from '@/stores/chat'
import { chatApi } from '@/api/chat'

export function useChat() {
  const store = useChatStore()
  const isLoading = ref(false)
  const inputMessage = ref('')
  
  const messages = computed(() => store.currentMessages)
  const sessions = computed(() => store.sessions)
  
  // 发送消息 (流式)
  async function sendMessage(content: string, attachments?: File[]) {
    if (!content.trim() && !attachments?.length) return
    
    isLoading.value = true
    
    try {
      // 1. 先添加用户消息到列表
      store.addMessage({
        type: 'user',
        content,
        attachments: attachments?.map(f => ({
          type: 'image',
          url: URL.createObjectURL(f)
        }))
      })
      
      // 2. 创建AI消息占位
      const aiMessageId = store.addMessage({
        type: 'ai',
        content: '',
        isStreaming: true
      })
      
      // 3. 发送请求 (流式)
      const response = await chatApi.sendMessageStream({
        sessionId: store.currentSessionId,
        message: content,
        attachments: attachments
      })
      
      // 4. 处理流式响应
      const reader = response.body?.getReader()
      const decoder = new TextDecoder()
      let fullContent = ''
      
      while (true) {
        const { done, value } = await reader!.read()
        if (done) break
        
        const chunk = decoder.decode(value)
        const lines = chunk.split('\n')
        
        for (const line of lines) {
          if (line.startsWith('data:')) {
            const data = JSON.parse(line.slice(5))
            if (data.content) {
              fullContent += data.content
              store.updateMessageContent(aiMessageId, fullContent)
            }
            if (data.citations) {
              store.updateMessageCitations(aiMessageId, data.citations)
            }
            if (data.suggestedQuestions) {
              store.setSuggestedQuestions(data.suggestedQuestions)
            }
          }
        }
      }
      
      store.finishMessageStreaming(aiMessageId)
      
    } catch (error) {
      console.error('Failed to send message:', error)
      store.addMessage({
        type: 'system',
        content: '发送失败，请稍后重试'
      })
    } finally {
      isLoading.value = false
    }
  }
  
  return {
    messages,
    sessions,
    isLoading,
    inputMessage,
    sendMessage
  }
}
```

**验证标准**:
- [ ] 消息能正确发送和显示
- [ ] 流式响应实时更新
- [ ] 图片上传正常
- [ ] 推荐问题可点击
- [ ] 会话历史可切换

---

## Week 6: 前端基础框架与更多页面

### Day 1-2: 前端基础框架搭建

#### 任务6.3: 项目基础架构
**文件**: `src/main.ts`, `src/App.vue`, `src/router/index.ts`, `src/stores/`

**功能要求**:
1. Vue 3应用初始化
2. Vue Router配置
3. Pinia状态管理
4. Element Plus组件库
5. Axios请求拦截器
6. 全局样式和主题

**路由配置**:
```typescript
// src/router/index.ts
import { createRouter, createWebHistory } from 'vue-router'
import { useUserStore } from '@/stores/user'

const routes = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/views/auth/LoginView.vue'),
    meta: { public: true }
  },
  {
    path: '/register',
    name: 'Register',
    component: () => import('@/views/auth/RegisterView.vue'),
    meta: { public: true }
  },
  {
    path: '/',
    component: () => import('@/layouts/MainLayout.vue'),
    children: [
      {
        path: '',
        name: 'Chat',
        component: () => import('@/views/chat/ChatView.vue')
      },
      {
        path: 'health',
        name: 'Health',
        component: () => import('@/views/health/HealthView.vue')
      },
      {
        path: 'import',
        name: 'Import',
        component: () => import('@/views/import/ImportView.vue')
      },
      {
        path: 'profile',
        name: 'Profile',
        component: () => import('@/views/profile/ProfileView.vue')
      }
    ]
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

// 路由守卫
router.beforeEach((to, from, next) => {
  const userStore = useUserStore()
  
  if (!to.meta.public && !userStore.isLoggedIn) {
    next('/login')
  } else if (to.path === '/login' && userStore.isLoggedIn) {
    next('/')
  } else {
    next()
  }
})

export default router
```

**验证标准**:
- [ ] 路由能正常跳转
- [ ] 路由守卫工作正常
- [ ] 状态管理正常工作
- [ ] 组件库正常使用

---

### Day 3-5: 健康档案页面

#### 任务6.4: 健康档案页面
**文件**: `src/views/health/HealthView.vue`

**功能要求**:
1. 健康数据概览卡片 (步数、睡眠、心率)
2. 数据趋势图表 (ECharts)
3. 数据列表展示
4. 日期筛选
5. 数据导入入口

**页面结构**:
```vue
<template>
  <div class="health-view">
    <!-- 页面标题 -->
    <header class="page-header">
      <h1>健康档案</h1>
      <el-date-picker
        v-model="dateRange"
        type="daterange"
        range-separator="至"
        start-placeholder="开始日期"
        end-placeholder="结束日期"
        @change="loadData"
      />
    </header>
    
    <!-- 数据概览卡片 -->
    <div class="data-cards">
      <HealthDataCard
        v-for="card in summaryCards"
        :key="card.type"
        :icon="card.icon"
        :title="card.title"
        :value="card.value"
        :unit="card.unit"
        :trend="card.trend"
        :color="card.color"
      />
    </div>
    
    <!-- 趋势图表 -->
    <div class="charts-section">
      <el-tabs v-model="activeChart">
        <el-tab-pane label="步数趋势" name="steps">
          <StepsChart :data="stepsData" />
        </el-tab-pane>
        <el-tab-pane label="睡眠分析" name="sleep">
          <SleepChart :data="sleepData" />
        </el-tab-pane>
        <el-tab-pane label="心率变化" name="heartRate">
          <HeartRateChart :data="heartRateData" />
        </el-tab-pane>
      </el-tabs>
    </div>
    
    <!-- 数据列表 -->
    <div class="data-table-section">
      <div class="section-header">
        <h3>详细数据</h3>
        <el-button type="primary" @click="goToImport">
          <el-icon><Upload /></el-icon>
          导入数据
        </el-button>
      </div>
      <el-table :data="tableData" stripe>
        <el-table-column prop="date" label="日期" width="120" />
        <el-table-column prop="steps" label="步数" width="100" />
        <el-table-column prop="sleep" label="睡眠时长" width="100" />
        <el-table-column prop="sleepQuality" label="睡眠质量" width="100" />
        <el-table-column prop="restingHeartRate" label="静息心率" width="100" />
      </el-table>
      <el-pagination
        v-model:current-page="currentPage"
        v-model:page-size="pageSize"
        :total="total"
        layout="prev, pager, next"
        @change="loadData"
      />
    </div>
  </div>
</template>
```

**验证标准**:
- [ ] 数据概览卡片正确显示
- [ ] 图表正确渲染
- [ ] 数据列表分页正常
- [ ] 日期筛选生效

---

## 集成测试清单

### 功能测试
- [ ] 页面能正常加载
- [ ] 数据能正确显示
- [ ] 图表能正常渲染
- [ ] 筛选功能正常
- [ ] 分页功能正常
- [ ] 响应式布局正常

### 兼容性测试
- [ ] Chrome浏览器
- [ ] Safari浏览器 (iOS)
- [ ] 微信内置浏览器
- [ ] 不同屏幕尺寸 (手机、平板)

---

## 交付物清单

### 代码文件
1. `src/main.ts` - 应用入口
2. `src/App.vue` - 根组件
3. `src/router/index.ts` - 路由配置
4. `src/stores/` - 状态管理
5. `src/layouts/MainLayout.vue` - 主布局
6. `src/views/chat/ChatView.vue` - 聊天页面
7. `src/views/health/HealthView.vue` - 健康档案页面
8. `src/views/auth/LoginView.vue` - 登录页面
9. `src/components/ChatMessage/` - 聊天消息组件
10. `src/components/HealthCard/` - 健康数据卡片组件
11. `src/composables/useChat.ts` - 聊天组合式函数
12. `src/api/chat.ts` - 聊天API封装
13. `src/utils/request.ts` - HTTP请求封装

### 配置文件
1. `package.json` - 依赖配置
2. `vite.config.ts` - Vite配置
3. `tsconfig.json` - TypeScript配置

---

## 下一步

Phase 3完成后，进入Phase 4: 更多页面与优化

---

*本文档由 AI 助手根据技术方案文档生成，用于指导 Phase 3 开发工作。*
