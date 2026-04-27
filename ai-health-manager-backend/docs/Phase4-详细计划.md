# Phase 4 详细实施计划

**项目**: AI健康管家 - 多模态智能健康管理Agent系统  
**阶段**: Phase 4 前端对接与系统优化  
**计划日期**: 2026-04-19 至 2026-05-10 (3周)  
**状态**: 📋 **计划中**

---

## 1. 阶段目标

### 1.1 总体目标
完成前端H5应用与后端API的全面对接，实现可交互的AI健康管家产品，并进行系统性能优化。

### 1.2 具体目标

| 目标编号 | 目标描述 | 优先级 | 验收标准 |
|---------|---------|--------|---------|
| G1 | 完成前端Agent调用接口封装 | P0 | 所有Agent API可正常调用，错误处理完善 |
| G2 | 实现对话UI组件 | P0 | 支持文本/图片消息、流式响应、推荐问题 |
| G3 | 实现健康档案管理功能 | P0 | 数据导入、可视化展示、历史趋势分析 |
| G4 | 实现用户画像系统 | P1 | 画像自动提取、展示、更新机制 |
| P5 | 系统性能优化 | P1 | API响应<2s，前端首屏<3s，缓存命中率>80% |
| P6 | 实现Agent结果可视化组件 | P2 | 营养分析、环境数据、运动计划的可视化展示 |

---

## 2. 任务分解与排期

### 2.1 第一周 (4.19-4.25): 前端基础与API对接

#### 2.1.1 前端项目初始化 (Day 1)

**任务编号**: F1  
**任务名称**: 前端项目初始化与依赖安装  
**负责人**: 前端开发  
**预估工时**: 4h  
**详细内容**:
- 创建Vue 3 + TypeScript项目
- 安装核心依赖: Element Plus, VueUse, Axios, Pinia
- 配置Tailwind CSS
- 设置项目目录结构
- 配置ESLint + Prettier

**输出物**:
- 可运行的前端项目基础框架
- README.md开发说明

---

#### 2.1.2 API客户端封装 (Day 1-2)

**任务编号**: F2  
**任务名称**: HTTP客户端与API接口封装  
**负责人**: 前端开发  
**预估工时**: 8h  
**详细内容**:
1. **HTTP客户端封装** (`utils/http.ts`)
   - 创建axios实例
   - 配置baseURL、timeout
   - 请求拦截器: 添加Authorization头
   - 响应拦截器: 统一错误处理、token刷新

2. **API模块封装** (`api/`)
   - `chat.ts`: 对话相关API (/api/v1/chat/*)
   - `agents.ts`: Agent API (/api/v1/agents/*)
   - `health.ts`: 健康档案API (/api/v1/health/*)
   - `user.ts`: 用户相关API (/api/v1/user/*)

3. **TypeScript类型定义** (`types/`)
   - API请求/响应类型
   - 业务数据模型类型

**输出物**:
- `utils/http.ts`
- `api/`目录下各模块
- `types/`目录下类型定义

---

#### 2.1.3 Agent调用模块封装 (Day 2-3)

**任务编号**: F3  
**任务名称**: Agent调用与流式响应处理  
**负责人**: 前端开发  
**预估工时**: 12h  
**详细内容**:
1. **Agent调用封装** (`api/agents.ts`)
   ```typescript
   // 统一对话接口
   sendChatMessage(params: ChatRequest): Promise<ChatResponse>
   
   // Agent专用接口
   analyzeNutrition(params: NutritionRequest): Promise<NutritionResponse>
   queryEnvironment(params: EnvironmentRequest): Promise<EnvironmentResponse>
   generateExercisePlan(params: ExerciseRequest): Promise<ExerciseResponse>
   ```

2. **流式响应处理** (`composables/useStreaming.ts`)
   - 使用EventSource或Fetch + ReadableStream
   - 实时显示AI回复内容
   - 处理流式数据解析

3. **错误处理与重试** (`utils/error-handler.ts`)
   - 网络错误处理
   - API错误统一提示
   - 自动重试机制

**输出物**:
- `api/agents.ts` 完整封装
- `composables/useStreaming.ts` 流式处理Hook
- 错误处理工具函数

---

#### 2.1.4 对话UI组件开发 (Day 3-5)

**任务编号**: F4  
**任务名称**: 对话界面组件开发  
**负责人**: 前端开发  
**预估工时**: 16h  
**详细内容**:
1. **消息组件** (`components/chat/`)
   - `ChatMessage.vue`: 单条消息组件
     - 用户消息样式(右侧、蓝色背景)
     - AI消息样式(左侧、白色背景)
     - 图片消息预览
     - 时间戳显示
   - `MessageContent.vue`: 消息内容渲染
     - 纯文本渲染
     - Markdown渲染(代码块、列表等)
     - 结构化数据展示

2. **输入组件** (`components/chat/`)
   - `ChatInput.vue`: 消息输入框
     - 文本输入(多行、自动增高)
     - 图片上传按钮
     - 发送按钮(快捷键支持)
     - 输入状态指示
   - `ImageUploader.vue`: 图片上传组件
     - 拖拽上传
     - 预览和删除
     - 上传进度显示

3. **推荐问题组件** (`components/chat/`)
   - `SuggestedQuestions.vue`: 推荐问题卡片
     - 问题列表展示
     - 点击快速提问
     - 分类图标显示

4. **会话容器** (`views/ChatView.vue`)
   - 消息列表滚动区域
   - 自动滚动到底部
   - 加载更多历史消息
   - 空状态展示

**输出物**:
- `components/chat/` 目录下所有组件
- `views/ChatView.vue` 聊天页面
- 组件样式和类型定义

---

### 2.2 第二周 (4.26-5.2): 健康档案与可视化

#### 2.2.1 健康档案管理模块 (Day 6-8)

**任务编号**: F5  
**任务名称**: 健康档案数据导入与管理  
**负责人**: 前端开发  
**预估工时**: 16h  
**详细内容**:
1. **数据导入组件** (`components/health/`)
   - `DataImport.vue`: 数据导入向导
     - 选择数据类型(步数/睡眠/心率/全部)
     - 选择文件格式(CSV/JSON)
     - 文件上传区域(拖拽支持)
     - 数据预览和确认
   - `ImportProgress.vue`: 导入进度显示
     - 进度条展示
     - 成功/失败统计
     - 错误详情查看

2. **档案展示组件** (`components/health/`)
   - `HealthProfile.vue`: 健康档案总览
     - 用户基本信息卡片
     - 数据统计概览(总步数/平均睡眠等)
     - 最近数据趋势
   - `StepsChart.vue`: 步数趋势图
   - `SleepChart.vue`: 睡眠分析图
   - `HeartRateChart.vue`: 心率趋势图

3. **健康档案页面** (`views/HealthView.vue`)
   - 整体布局设计
   - 数据筛选和日期范围选择
   - 数据导出功能

**输出物**:
- `components/health/` 目录下组件
- `views/HealthView.vue` 健康档案页面
- 图表组件和样式

---

#### 2.2.2 数据可视化组件 (Day 8-10)

**任务编号**: F6  
**任务名称**: Agent结果可视化组件  
**负责人**: 前端开发  
**预估工时**: 12h  
**详细内容**:
1. **营养分析可视化** (`components/visualization/`)
   - `NutritionChart.vue`: 营养成分饼图/柱状图
   - `CalorieCard.vue`: 热量统计卡片
   - `NutritionAdvice.vue`: 饮食建议展示

2. **环境数据可视化** (`components/visualization/`)
   - `AirQualityCard.vue`: 空气质量指数展示
   - `WeatherCard.vue`: 天气信息卡片
   - `EnvironmentAdvice.vue`: 环境建议展示

3. **运动计划可视化** (`components/visualization/`)
   - `ExercisePlan.vue`: 训练计划展示
   - `ExerciseCard.vue`: 运动项目卡片
   - `ProgressChart.vue`: 进度追踪图

**输出物**:
- `components/visualization/` 目录下组件
- 可视化组件样式和类型定义

---

### 2.3 第三周 (5.3-5.10): 性能优化与用户画像

#### 2.3.1 系统性能优化 (Day 11-13)

**任务编号**: B1  
**任务名称**: 后端API性能优化  
**负责人**: 后端开发  
**预估工时**: 16h  
**详细内容**:
1. **API响应优化**
   - 实现Redis缓存层 (`app/cache/`)
     - Agent结果缓存(5分钟TTL)
     - 用户画像缓存(1小时TTL)
     - RAG检索结果缓存(10分钟TTL)
   - 数据库查询优化
     - 添加常用查询索引
     - 实现查询结果分页
   - 异步处理
     - 画像提取改为Celery异步任务
     - 非关键日志异步写入

2. **缓存实现** (`app/cache/cache_manager.py`)
   ```python
   class CacheManager:
       def __init__(self, redis_client):
           self.redis = redis_client
       
       async def get_agent_result(self, cache_key: str) -> dict | None:
           # 获取Agent结果缓存
           pass
       
       async def set_agent_result(self, cache_key: str, result: dict, ttl: int = 300):
           # 设置Agent结果缓存
           pass
   ```

3. **性能监控**
   - 添加API响应时间日志
   - 实现慢查询检测
   - 缓存命中率监控

**输出物**:
- `app/cache/` 缓存模块
- 数据库迁移脚本(添加索引)
- Celery任务配置
- 性能监控日志

**验收标准**:
- API平均响应时间 < 2s (P95 < 3s)
- 缓存命中率 > 80%
- 数据库慢查询比例 < 5%

---

#### 2.3.2 用户画像系统 (Day 13-15)

**任务编号**: B2  
**任务名称**: 用户画像自动提取与展示  
**负责人**: 全栈开发  
**预估工时**: 16h  
**详细内容**:
1. **画像自动提取** (`app/services/profile_extractor.py`)
   - 实现对话画像提取Pipeline
     - 从对话中提取健康信息
     - 使用LLM进行信息抽取
     - 置信度评分和过滤
   - 异步画像更新任务
     - Celery任务实现
     - 增量更新策略

2. **画像展示API** (`app/api/v1/profile.py`)
   - 获取用户画像接口
   - 画像历史版本接口
   - 画像字段更新记录

3. **前端画像展示** (`views/ProfileView.vue`)
   - 画像总览页面
     - 基本信息卡片
     - 健康状况标签
     - 生活习惯图表
   - 画像更新历史
   - 画像编辑功能(部分字段)

**输出物**:
- `app/services/profile_extractor.py`
- `app/api/v1/profile.py`
- `views/ProfileView.vue`
- 前端画像组件

**验收标准**:
- 画像自动提取准确率 > 70%
- 画像展示页面加载 < 1s
- 支持至少10个画像字段展示

---

#### 2.3.3 前端性能优化 (Day 15-17)

**任务编号**: F7  
**任务名称**: 前端性能优化与打包  
**负责人**: 前端开发  
**预估工时**: 12h  
**详细内容**:
1. **代码优化**
   - 组件懒加载配置
   - 路由懒加载
   - 图片懒加载
   - 虚拟列表(消息列表优化)

2. **构建优化**
   - Vite构建配置优化
   - 代码分割策略
   - Gzip压缩配置
   - 资源CDN配置

3. **缓存策略**
   - Service Worker配置
   - 静态资源缓存
   - API响应缓存

4. **性能监控**
   - 首屏加载时间监控
   - 组件渲染时间监控
   - 性能指标上报

**输出物**:
- `vite.config.ts` 优化配置
- Service Worker配置文件
- 性能监控工具函数

**验收标准**:
- 首屏加载时间 < 3s
- 打包后总大小 < 2MB
- Lighthouse性能评分 > 80

---

## 3. 技术实现要点

### 3.1 前端架构

```
frontend/
├── src/
│   ├── api/                    # API接口封装
│   │   ├── agents.ts          # Agent相关API
│   │   ├── chat.ts            # 对话API
│   │   ├── health.ts          # 健康档案API
│   │   └── user.ts            # 用户API
│   ├── components/            # 组件
│   │   ├── chat/              # 聊天组件
│   │   ├── health/            # 健康档案组件
│   │   ├── visualization/     # 可视化组件
│   │   └── common/            # 通用组件
│   ├── composables/           # 组合式函数
│   │   ├── useChat.ts         # 聊天逻辑
│   │   ├── useStreaming.ts    # 流式响应
│   │   └── useHealth.ts       # 健康档案
│   ├── stores/                # Pinia状态管理
│   │   ├── chat.ts            # 聊天状态
│   │   ├── user.ts            # 用户状态
│   │   └── health.ts          # 健康档案状态
│   ├── views/                 # 页面
│   │   ├── ChatView.vue       # 聊天页面
│   │   ├── HealthView.vue     # 健康档案页面
│   │   └── ProfileView.vue    # 用户画像页面
│   ├── utils/                 # 工具函数
│   │   ├── http.ts            # HTTP客户端
│   │   ├── error-handler.ts   # 错误处理
│   │   └── formatters.ts      # 格式化函数
│   ├── App.vue
│   └── main.ts
├── vite.config.ts
└── package.json
```

### 3.2 关键接口定义

#### 3.2.1 流式对话接口

```typescript
// 请求
interface ChatStreamRequest {
  message: string;
  sessionId?: string;
  attachments?: Attachment[];
}

// 流式响应数据类型
interface ChatStreamChunk {
  type: 'content' | 'citation' | 'suggestion' | 'error' | 'end';
  data: string | Citation | SuggestedQuestion | ErrorInfo;
}

// Hook封装
function useChatStream() {
  const sendMessage = async (
    params: ChatStreamRequest,
    onChunk: (chunk: ChatStreamChunk) => void
  ) => {
    const response = await fetch('/api/v1/chat/stream', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(params),
    });
    
    const reader = response.body?.getReader();
    const decoder = new TextDecoder();
    
    while (reader) {
      const { done, value } = await reader.read();
      if (done) break;
      
      const chunk = decoder.decode(value);
      const lines = chunk.split('\n\n');
      
      for (const line of lines) {
        if (line.startsWith('data: ')) {
          const data = JSON.parse(line.slice(6));
          onChunk(data);
        }
      }
    }
  };
  
  return { sendMessage };
}
```

#### 3.2.2 文件上传组件

```typescript
// 图片上传组件
interface ImageUploaderProps {
  maxSize?: number;        // 最大文件大小(MB)
  accept?: string;         // 接受文件类型
  multiple?: boolean;      // 是否允许多选
  onUpload: (files: UploadedFile[]) => void;
}

interface UploadedFile {
  id: string;
  name: string;
  url: string;
  thumbnailUrl?: string;
  width?: number;
  height?: number;
  size: number;
}

// Hook封装
function useImageUploader() {
  const uploadImage = async (file: File): Promise<UploadedFile> => {
    const formData = new FormData();
    formData.append('file', file);
    formData.append('type', 'chat');
    
    const response = await http.post('/api/v1/upload/image', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
    
    return response.data;
  };
  
  return { uploadImage };
}
```

### 3.3 性能优化策略

#### 3.3.1 后端优化

| 优化项 | 具体措施 | 预期效果 |
|-------|---------|---------|
| **缓存层** | Redis缓存Agent结果、用户画像、RAG检索 | API响应提升50% |
| **数据库优化** | 添加索引、查询优化、连接池 | 数据库查询<100ms |
| **异步处理** | 画像提取、日志写入改为Celery异步 | 主流程响应提升30% |
| **流式响应** | 对话接口支持SSE流式输出 | 首字节响应<500ms |

#### 3.3.2 前端优化

| 优化项 | 具体措施 | 预期效果 |
|-------|---------|---------|
| **代码分割** | 路由懒加载、组件动态导入 | 首屏JS<500KB |
| **资源优化** | 图片压缩、SVG图标、字体优化 | 静态资源<1MB |
| **缓存策略** | Service Worker、HTTP缓存 | 二次访问<1s |
| **渲染优化** | 虚拟列表、防抖节流、懒加载 | 页面流畅度60fps |

---

## 4. 接口对接清单

### 4.1 已完成接口 (可直接对接)

| 接口 | 路径 | 状态 | 前端状态 |
|------|------|------|---------|
| 统一对话 | POST /api/v1/chat/send | ✅ 完成 | 🔄 待对接 |
| Agent列表 | GET /api/v1/agents | ✅ 完成 | 🔄 待对接 |
| 营养分析 | POST /api/v1/agents/nutrition/analyze | ✅ 完成 | 🔄 待对接 |
| 环境查询 | POST /api/v1/agents/environment/query | ✅ 完成 | 🔄 待对接 |
| 运动计划 | POST /api/v1/agents/exercise/plan | ✅ 完成 | 🔄 待对接 |

### 4.2 需要新增/修改的接口

| 接口 | 路径 | 优先级 | 说明 |
|------|------|--------|------|
| 流式对话 | POST /api/v1/chat/stream | P0 | SSE流式响应 |
| 图片上传 | POST /api/v1/upload/image | P0 | 图片上传功能 |
| 获取健康档案 | GET /api/v1/health/profile | P0 | 健康档案查询 |
| 导入健康数据 | POST /api/v1/health/import | P0 | 批量导入数据 |
| 获取用户画像 | GET /api/v1/user/profile | P1 | 用户画像展示 |
| 获取会话历史 | GET /api/v1/chat/sessions | P1 | 会话列表 |
| 获取消息历史 | GET /api/v1/chat/messages | P1 | 消息记录 |

---

## 5. 风险与应对

### 5.1 技术风险

| 风险 | 概率 | 影响 | 应对策略 |
|------|------|------|---------|
| 流式响应实现复杂 | 中 | 高 | 调研成熟的SSE方案，预留2天buffer |
| 图片上传性能问题 | 低 | 中 | 使用压缩、分片上传，OSS直传 |
| 前后端类型不一致 | 中 | 中 | 使用OpenAPI生成类型，严格code review |
| 浏览器兼容性问题 | 低 | 中 | 使用polyfill，测试覆盖主流浏览器 |

### 5.2 进度风险

| 风险 | 概率 | 影响 | 应对策略 |
|------|------|------|---------|
| 工作量估算不足 | 中 | 高 | 每周review进度，及时调整范围 |
| 后端接口延迟 | 中 | 高 | 使用mock数据并行开发 |
| 需求变更 | 低 | 中 | 冻结核心需求，变更走评估流程 |

---

## 6. 里程碑与验收

### 6.1 里程碑

| 里程碑 | 日期 | 交付物 | 验收标准 |
|-------|------|--------|---------|
| M1 | 4.25 (周五) | 前端基础框架、API封装完成 | 项目可运行，API调用正常 |
| M2 | 4.30 (周三) | 对话功能完整可用 | 可发送消息、接收回复、显示推荐问题 |
| M3 | 5.5 (周一) | 健康档案功能完成 | 数据导入、可视化展示正常 |
| M4 | 5.10 (周六) | Phase 4完成 | 所有P0功能完成，性能达标 |

### 6.2 验收标准

#### 功能验收

| 功能模块 | 验收项 | 通过标准 |
|---------|--------|---------|
| 对话功能 | 文本消息发送 | 消息发送成功，AI回复正确显示 |
| | 图片上传 | 图片上传成功，可随消息发送 |
| | 流式响应 | 内容实时显示，无卡顿 |
| | 推荐问题 | 显示3个推荐问题，点击可发送 |
| 健康档案 | CSV导入 | 支持步数/睡眠/心率数据导入 |
| | 数据可视化 | 图表正确显示，支持筛选 |
| | 趋势分析 | 显示7/30/90天趋势 |
| Agent调用 | 营养分析 | 返回结构化营养数据 |
| | 环境查询 | 返回空气质量/天气数据 |
| | 运动计划 | 返回训练计划 |

#### 性能验收

| 指标 | 目标值 | 测试方法 |
|------|--------|---------|
| 首屏加载时间 | < 3s | Lighthouse |
| API响应时间(P95) | < 2s | 压力测试 |
| 流式响应首字节 | < 500ms | 网络面板 |
| 页面流畅度 | 60fps | Performance面板 |
| 缓存命中率 | > 80% | Redis监控 |

#### 兼容性验收

| 环境 | 版本 | 验证项 |
|------|------|--------|
| Chrome | 最新版 | 功能完整 |
| Safari | iOS 15+ | 功能完整 |
| 微信内置浏览器 | 最新版 | 功能完整 |

---

## 7. 附录

### 7.1 开发环境配置

#### 后端环境变量

```bash
# 数据库
DATABASE_URL=postgresql+asyncpg://user:pass@localhost/health_manager

# Redis
REDIS_URL=redis://localhost:6379/0

# LLM
DEEPSEEK_API_KEY=sk-xxx

# 文件存储
MINIO_ENDPOINT=localhost:9000
MINIO_ACCESS_KEY=minioadmin
MINIO_SECRET_KEY=minioadmin
```

#### 前端环境变量

```bash
# .env.development
VITE_API_BASE_URL=http://localhost:8000/api/v1
VITE_APP_TITLE=AI健康管家(开发)

# .env.production
VITE_API_BASE_URL=https://api.health-manager.com/api/v1
VITE_APP_TITLE=AI健康管家
```

### 7.2 开发规范

#### 前端代码规范

1. **命名规范**
   - 组件名: PascalCase (e.g., `ChatMessage.vue`)
   - 组合式函数: camelCase前缀use (e.g., `useChat.ts`)
   - 类型定义: PascalCase后缀Type (e.g., `MessageType`)

2. **文件组织**
   - 组件放在 `components/` 按功能分类
   - 页面放在 `views/`
   - 组合式函数放在 `composables/`
   - API封装放在 `api/`

3. **代码风格**
   - 使用ESLint + Prettier
   - 组件props使用TypeScript类型定义
   - 优先使用组合式API (`<script setup>`)

#### Git提交规范

```
类型(范围): 简短描述

详细描述（可选）

Fixes #问题编号
```

类型:
- `feat`: 新功能
- `fix`: 修复
- `docs`: 文档
- `style`: 格式调整
- `refactor`: 重构
- `perf`: 性能优化
- `test`: 测试
- `chore`: 构建/工具

---

**文档版本**: v1.0  
**最后更新**: 2026-04-19  
**作者**: AI技术团队
