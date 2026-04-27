# Phase 1 执行计划: 核心Agent、对话功能与前端聊天页面

## 概述
- **阶段目标**: 实现Agent编排器、健康顾问Agent核心功能、用户画像管理、对话接口(含流式响应)、前端聊天页面
- **时间预估**: 2周 (10个工作日)
- **依赖条件**: 已完成基础架构、数据模型、LLM Provider基础实现

## 关键调整说明
**⚡ 本计划已将前端聊天页面从 Phase 3 提前至 Phase 1，原因：**
1. 让用户尽早看到可视化界面，提升开发反馈效率
2. 前后端并行开发，缩短整体交付周期
3. 前端页面可以与后端API同步迭代优化

---

## Week 1: Agent核心实现与前端框架搭建

### Day 1: 前端框架搭建

#### 任务0.1: 前端项目初始化
**目录**: `ai-health-manager-frontend/`

**技术栈**:
- Vue 3 (Composition API)
- TypeScript
- Vite (构建工具)
- Element Plus (UI组件库)
- Pinia (状态管理)
- Vue Router 4 (路由)
- Axios (HTTP客户端)

**初始化命令**:
```bash
# 创建项目
npm create vue@latest ai-health-manager-frontend
cd ai-health-manager-frontend

# 安装依赖
npm install
npm install element-plus pinia vue-router axios
npm install -D sass

# 安装TypeScript类型
npm install -D @types/node
```

**验证标准**:
- [ ] 项目能正常启动 (`npm run dev`)
- [ ] TypeScript编译无错误
- [ ] 热更新正常工作

---

### Day 1-2: Agent编排器 (AgentOrchestrator)

#### 任务1.1: 实现编排器核心类
**文件**: `app/agents/orchestrator.py`

**功能要求**:
1. 实现 `AgentOrchestrator` 类
2. 任务依赖解析 (resolve_deps)
3. 并行/串行调度策略
4. 超时控制机制
5. 失败重试逻辑
6. 结果聚合

**核心数据结构**:
```python
class OrchestratorState(TypedDict):
    tasks: list[dict]
    user_profile: dict
    pending: list[str]
    running: list[str]
    completed: dict[str, dict]
    failed: dict[str, str]
    timeout_seconds: int
    max_retries: int
```

**验证标准**:
- [ ] 能正确解析任务依赖关系
- [ ] 并行任务同时执行
- [ ] 串行任务按依赖顺序执行
- [ ] 超时任务自动标记为失败
- [ ] 失败任务重试指定次数

---

### Day 3-5: 健康顾问Agent (HealthAdvisorAgent)

#### 任务1.2: 实现LangGraph状态机
**文件**: `app/agents/health_advisor.py`, `app/agents/graphs/health_advisor_graph.py`

**状态定义**:
```python
class HealthAdvisorState(TypedDict):
    # 输入
    user_message: str
    attachments: list[dict]
    session_id: str
    user_id: str
    
    # 上下文
    user_profile: dict
    chat_history: list[dict]
    relevant_memories: list[dict]
    rag_context: list[dict]
    
    # 中间状态
    intent: str
    safety_flag: str | None
    sub_agent_tasks: list[dict]
    sub_agent_results: list[dict]
    
    # 输出
    response: str
    citations: list[dict]
    suggested_questions: list[str]
```

**状态图节点**:
1. `load_context` - 加载用户画像、历史对话、相关记忆
2. `classify_intent` - 意图识别与安全检查
3. `safety_check` - 安全条件路由
4. `urgent_reply` - 紧急就医提示生成
5. `dispatch` - 子Agent调度
6. `aggregate` - 子Agent结果聚合
7. `rag_retrieve` - RAG知识检索
8. `generate_reply` - LLM生成回复
9. `post_process` - 后处理(免责声明、推荐追问)

**验证标准**:
- [ ] 状态机能正确流转
- [ ] 安全检查能识别紧急症状
- [ ] 能正确路由到子Agent
- [ ] 能整合多Agent结果
- [ ] 生成回复符合医疗免责声明要求

---

#### 任务1.3: 实现意图识别
**文件**: `app/agents/health_advisor.py` (classify_intent节点)

**功能要求**:
1. 调用LLM进行意图分类
2. 识别危险症状并标记安全标志
3. 提取子意图列表

**意图类别**:
- `general_health` - 通用健康咨询
- `nutrition` - 营养/饮食相关
- `environment` - 环境/空气质量相关
- `exercise` - 运动/健身相关
- `multi_domain` - 跨领域问题

**验证标准**:
- [ ] 准确识别用户意图
- [ ] 正确标记胸痛、呼吸困难等紧急症状
- [ ] 正确处理多领域混合问题

---

### Week 2: 前端聊天页面与对话接口

#### 任务2.0: 前端聊天页面实现
**文件**: `src/views/chat/ChatView.vue`, `src/components/ChatMessage/`

**功能要求**:
1. 消息列表展示 (用户消息、AI回复)
2. 消息输入框 (支持多行、快捷键发送)
3. 图片上传按钮
4. 推荐问题展示
5. 流式响应显示 (打字机效果)
6. 会话历史侧边栏
7. 新会话按钮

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

#### 任务2.1: 用户画像管理
**文件**: `app/memory/user_profile.py`, `app/memory/profile_extractor.py`

**功能要求**:
1. 用户画像CRUD操作
2. 画像字段合并策略
3. 画像缓存管理 (Redis)
4. 自动画像提取 (Celery异步任务)
5. 画像在Agent中的注入

**画像数据结构** (已在技术方案中定义):
- basic_info: 基本信息
- health_status: 健康状况
- lifestyle: 生活习惯
- health_goals: 健康目标
- diet_preferences: 饮食偏好

**验证标准**:
- [ ] 能正确加载和保存用户画像
- [ ] 画像缓存命中率高
- [ ] 从对话中提取画像信息准确
- [ ] 画像合并策略正确

---

#### 任务2.2: 对话接口实现
**文件**: `app/api/chat.py`

**功能要求**:
1. 聊天消息发送/接收接口
2. 流式响应实现 (SSE - Server-Sent Events)
3. 会话管理 (创建、获取历史)
4. 上下文维护
5. 文件/图片上传处理

**接口清单**:
- `POST /api/v1/chat/sessions` - 创建会话
- `GET /api/v1/chat/sessions/{id}` - 获取会话信息
- `GET /api/v1/chat/sessions/{id}/messages` - 获取历史消息
- `POST /api/v1/chat/messages` - 发送消息 (非流式)
- `POST /api/v1/chat/messages/stream` - 发送消息 (流式SSE)

**验证标准**:
- [ ] 能正确创建和管理会话
- [ ] 流式响应实时到达
- [ ] 历史消息正确分页
- [ ] 图片/文件上传正常处理

---

#### 任务2.3: 用户认证接口
**文件**: `app/api/auth.py`

**功能要求**:
1. 用户注册接口
2. 用户登录接口
3. JWT Token生成与验证
4. Token刷新
5. 密码重置

**接口清单**:
- `POST /api/v1/auth/register` - 用户注册
- `POST /api/v1/auth/login` - 用户登录
- `POST /api/v1/auth/refresh` - 刷新Token
- `POST /api/v1/auth/logout` - 用户登出
- `POST /api/v1/auth/password-reset` - 密码重置

**验证标准**:
- [ ] 注册/登录流程正常
- [ ] JWT Token正确生成和验证
- [ ] Token刷新机制正常
- [ ] 受保护接口需要认证

---

## 集成测试清单

### 端到端测试场景
1. **完整对话流程**
   - 用户发送消息 → Agent处理 → 流式响应 → 保存会话
   
2. **多Agent协作**
   - 用户询问饮食+运动 → 调度营养Agent+运动Agent → 聚合结果
   
3. **安全检查**
   - 用户描述胸痛 → 触发紧急就医提示
   
4. **用户画像更新**
   - 对话中提及过敏 → 异步更新画像 → 后续对话体现

---

## 交付物清单

### 后端代码文件
1. `app/agents/orchestrator.py` - Agent编排器
2. `app/agents/health_advisor.py` - 健康顾问Agent
3. `app/agents/graphs/health_advisor_graph.py` - LangGraph状态机
4. `app/memory/user_profile.py` - 用户画像管理
5. `app/memory/profile_extractor.py` - 画像提取器
6. `app/api/chat.py` - 对话接口
7. `app/api/auth.py` - 认证接口

### 前端代码文件
1. `ai-health-manager-frontend/package.json` - 项目配置
2. `ai-health-manager-frontend/src/main.ts` - 应用入口
3. `ai-health-manager-frontend/src/App.vue` - 根组件
4. `ai-health-manager-frontend/src/router/index.ts` - 路由配置
5. `ai-health-manager-frontend/src/stores/chat.ts` - 聊天状态管理
6. `ai-health-manager-frontend/src/views/chat/ChatView.vue` - 聊天页面
7. `ai-health-manager-frontend/src/components/ChatMessage/ChatMessage.vue` - 消息组件
8. `ai-health-manager-frontend/src/composables/useChat.ts` - 聊天逻辑封装
9. `ai-health-manager-frontend/src/api/chat.ts` - 聊天API封装

### 测试文件
1. `tests/test_orchestrator.py` - 编排器测试
2. `tests/test_health_advisor.py` - 健康顾问Agent测试
3. `tests/test_chat_api.py` - 对话接口测试
4. `tests/test_auth.py` - 认证接口测试
5. `ai-health-manager-frontend/src/components/__tests__/ChatMessage.spec.ts` - 消息组件测试

### 文档
1. `docs/执行计划-Phase1-核心Agent与对话功能.md` (本文档)
2. `docs/API文档-对话接口.md` (待生成)
3. `docs/Agent架构说明.md` (待生成)

---

## 备注

1. **依赖管理**: 每个任务的依赖关系已在任务描述中标注，请按顺序执行
2. **代码审查**: 建议每完成一个模块后进行代码审查
3. **文档同步**: 代码实现与文档保持同步更新
4. **测试覆盖**: 核心功能要求单元测试覆盖率>80%
5. **性能基准**: 对话响应时间<3秒，流式首字节<500ms

---

*本文档由 AI 助手根据技术方案文档生成，用于指导 Phase 1 开发工作。*
