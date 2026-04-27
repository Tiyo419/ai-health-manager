# AI健康管家 - 后端MVP设计文档

## 概述

后端MVP聚焦于核心对话能力：健康顾问Agent（主Agent）+ FastAPI接口 + 简化基础设施。不含前端、不含子Agent实现、不含健康档案管理API。

## 范围

### 包含
- FastAPI后端框架（JWT认证、限流、CORS）
- 健康顾问Agent（LangGraph完整状态机）
- AgentOrchestrator编排层骨架（预留子Agent接口）
- 对话接口 `POST /api/v1/chat`
- 推荐问题接口 `GET /api/v1/suggestions`
- 用户画像管理（自动提取+合并）
- 三级记忆系统（简化版）
- RAG知识检索（本地文件+TF-IDF）
- DeepSeek V3 LLM接入

### 不包含
- 前端H5
- 营养分析Agent、环境感知Agent、运动规划Agent（仅留注册接口）
- 健康档案管理API（数据导入/查询/删除）
- Elasticsearch、Redis、MinIO
- Celery异步任务队列
- 图片上传/OCR功能

## 技术选型

| 组件 | MVP选择 | 后续升级 |
|------|---------|---------|
| Web框架 | FastAPI + Uvicorn | 不变 |
| Agent框架 | LangChain + LangGraph | 不变 |
| 数据库 | SQLite + SQLAlchemy | PostgreSQL |
| 缓存 | 内存dict | Redis |
| 向量检索 | 本地文件 + TF-IDF | ES dense_vector |
| LLM | DeepSeek V3 API | 不变 |
| 异步任务 | Python线程池 | Celery + Redis |
| 中文分词 | jieba | 不变 |

## 项目结构

```
ai-health-manager-backend/
├── app/
│   ├── __init__.py
│   ├── main.py                    # FastAPI入口
│   ├── config.py                  # 配置管理
│   ├── api/
│   │   ├── __init__.py
│   │   ├── deps.py                # 依赖注入
│   │   ├── auth.py                # JWT认证
│   │   └── v1/
│   │       ├── __init__.py
│   │       ├── router.py          # v1路由汇总
│   │       ├── chat.py            # POST /api/v1/chat
│   │       └── suggestions.py     # GET /api/v1/suggestions
│   ├── agents/
│   │   ├── __init__.py
│   │   ├── base.py                # BaseAgent抽象类
│   │   ├── orchestrator.py        # AgentOrchestrator编排层
│   │   ├── health_advisor/
│   │   │   ├── __init__.py
│   │   │   ├── graph.py           # LangGraph状态图定义
│   │   │   ├── state.py           # HealthAdvisorState
│   │   │   ├── nodes.py           # 各节点实现
│   │   │   └── prompts.py         # Prompt模板
│   │   └── registry.py            # Agent注册中心
│   ├── memory/
│   │   ├── __init__.py
│   │   ├── short_term.py          # 短期记忆（内存dict）
│   │   ├── long_term.py           # 中长期记忆（SQLite）
│   │   └── profile.py             # 用户画像管理
│   ├── rag/
│   │   ├── __init__.py
│   │   ├── retriever.py           # RAG检索（TF-IDF）
│   │   └── knowledge_base/        # 本地知识库Markdown文件
│   │       └── README.md
│   ├── tools/
│   │   ├── __init__.py
│   │   ├── registry.py            # 工具注册中心
│   │   └── knowledge_search.py    # 知识库搜索工具
│   ├── models/
│   │   ├── __init__.py
│   │   ├── database.py            # SQLite连接+会话管理
│   │   ├── user.py                # 用户模型
│   │   ├── chat.py                # 对话历史模型
│   │   └── profile.py             # 用户画像模型
│   ├── schemas/
│   │   ├── __init__.py
│   │   ├── chat.py                # 对话请求/响应Schema
│   │   └── common.py              # 通用Schema
│   └── llm/
│       ├── __init__.py
│       └── deepseek.py            # DeepSeek API封装
├── data/
│   └── health.db                  # SQLite数据库（运行时生成）
├── requirements.txt
├── .env.example
└── README.md
```

## 核心对话流程：LangGraph状态机

### HealthAdvisorState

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
    intent: str                          # general_health | nutrition | environment | exercise | multi_domain
    safety_flag: str | None              # urgent | None
    sub_agent_tasks: list[dict]
    sub_agent_results: list[dict]

    # 输出
    response: str
    citations: list[dict]
    suggested_questions: list[str]
```

### 状态图

```
START → load_context → classify_intent → [条件路由]
  ├─ safety_flag == "urgent" → urgent_reply → post_process → END
  ├─ intent == "general_health" → rag_retrieve → generate_reply → post_process → END
  └─ intent 需要子Agent → dispatch → aggregate → generate_reply → post_process → END
```

### 各节点实现

| 节点 | 功能 | MVP实现 |
|------|------|---------|
| load_context | 加载用户画像、短期记忆、中长期记忆 | SQLite加载画像，内存加载最近10轮对话，中长期记忆返回空列表 |
| classify_intent | 意图分类 + 安全检查 | 调用DeepSeek，返回intent和safety_flag的JSON |
| urgent_reply | 紧急就医提示 | 返回固定模板，跳过所有Agent调用 |
| rag_retrieve | RAG知识库检索 | 本地Markdown文件 + jieba分词 + TF-IDF检索Top-5 |
| dispatch | 子Agent调度 | MVP中记录日志，返回空结果（预留接口） |
| aggregate | 聚合子Agent结果 | MVP中直接透传 |
| generate_reply | LLM生成回复 | 调用DeepSeek，注入画像+记忆+RAG上下文+对话历史 |
| post_process | 后处理 | 添加免责声明，生成推荐追问，异步触发画像提取 |

### 意图路由映射

| intent | safety_flag | 路由 |
|--------|-------------|------|
| * | urgent | urgent_reply |
| general_health | null | rag_retrieve → generate_reply |
| nutrition/environment/exercise/multi_domain | null | dispatch → aggregate → generate_reply |

## API接口设计

### POST /api/v1/auth/register

注册新用户。

请求：
```json
{
  "username": "string",
  "password": "string"
}
```

响应：
```json
{
  "user_id": "uuid",
  "username": "string",
  "token": "jwt_token"
}
```

### POST /api/v1/auth/login

用户登录。

请求：
```json
{
  "username": "string",
  "password": "string"
}
```

响应：
```json
{
  "token": "jwt_token",
  "user_id": "uuid"
}
```

### POST /api/v1/chat

发送消息，获取AI回复。需JWT认证。

请求：
```json
{
  "message": "string",
  "session_id": "uuid | null",
  "context": {
    "location": {"lat": 39.9, "lon": 116.4, "city": "北京"}
  },
  "attachments": []
}
```

响应：
```json
{
  "session_id": "uuid",
  "response": "AI回复文本",
  "citations": [{"source": "来源名", "content": "引用内容"}],
  "suggested_questions": ["推荐追问1", "推荐追问2", "推荐追问3"],
  "agent_trace": {
    "intent": "general_health",
    "safety_flag": null,
    "agents_called": [],
    "duration_ms": 1500
  }
}
```

### GET /api/v1/suggestions

获取推荐问题。需JWT认证。

请求参数：
- context: 可选，"chat" | "health" | "nutrition"
- count: 可选，默认5

响应：
```json
{
  "suggestions": [
    {
      "id": "uuid",
      "question": "问题文本",
      "category": "health",
      "icon": "🏥"
    }
  ]
}
```

## 数据模型

### users表

| 字段 | 类型 | 说明 |
|------|------|------|
| id | UUID | 主键 |
| username | VARCHAR(50) | 用户名，唯一 |
| password_hash | VARCHAR(128) | bcrypt哈希 |
| created_at | TIMESTAMP | 创建时间 |

### user_profiles表

| 字段 | 类型 | 说明 |
|------|------|------|
| id | UUID | 主键 |
| user_id | UUID | 外键→users.id，唯一 |
| basic_info | JSON | {age, gender, height_cm, weight_kg, bmi} |
| health_status | JSON | {chronic_diseases, allergies, medications, family_history} |
| lifestyle | JSON | {sleep_pattern, exercise_frequency, exercise_types, ...} |
| health_goals | JSON | [{type, target, deadline, priority, status}] |
| diet_preferences | JSON | {restrictions, disliked_foods, liked_foods, meal_pattern} |
| version | INTEGER | 画像版本号 |
| updated_at | TIMESTAMP | 最后更新时间 |
| created_at | TIMESTAMP | 创建时间 |

### chat_sessions表

| 字段 | 类型 | 说明 |
|------|------|------|
| id | UUID | 主键 |
| user_id | UUID | 外键→users.id |
| created_at | TIMESTAMP | 创建时间 |
| updated_at | TIMESTAMP | 更新时间 |

### chat_messages表

| 字段 | 类型 | 说明 |
|------|------|------|
| id | UUID | 主键 |
| session_id | UUID | 外键→chat_sessions.id |
| role | VARCHAR(20) | "user" 或 "assistant" |
| content | TEXT | 消息内容 |
| attachments | JSON | 附件列表 |
| citations | JSON | 引用来源 |
| suggested_questions | JSON | 推荐追问 |
| created_at | TIMESTAMP | 创建时间 |

## 记忆系统

### 三级记忆（MVP简化版）

| 层级 | 存储 | 检索方式 | 保留时长 |
|------|------|---------|---------|
| 短期记忆 | 内存dict（key=session_id） | 直接读取 | 当前会话，最近10轮 |
| 中期记忆 | SQLite chat_messages | 时间窗口查询 | 最近30天 |
| 长期记忆 | SQLite user_profiles | 直接读取 | 永久 |

### 用户画像自动提取

每轮对话后，用Python线程池异步调用DeepSeek提取用户健康信息：
1. 将本轮对话发送给DeepSeek，提取结构化健康信息
2. 置信度 >= 0.7 才写入
3. 合并策略：标量值直接覆盖，数组值追加去重（支持+/-前缀），目标值按type匹配更新
4. 写入SQLite user_profiles表，version+1

## RAG知识检索

### MVP实现

- 知识库：`app/rag/knowledge_base/` 目录下的Markdown文件
- 分块：按段落（空行分隔）切分
- 索引：启动时加载，jieba分词 + scikit-learn TF-IDF向量化
- 检索：用户查询分词后计算TF-IDF余弦相似度，返回Top-5
- 输出：带来源标注的文本片段，注入generate_reply prompt

### 后续升级路径

BGE-M3向量化 → ES dense_vector索引 → 混合检索（文本+向量） → 重排序

## 安全性

### 认证
- JWT Token认证，HS256签名
- Token有效期24小时
- 所有/api/v1/下接口需Bearer token（auth接口除外）

### 限流
- 通用限流：100请求/15分钟/用户（内存计数器）
- LLM限流：20请求/小时/用户

### 医疗安全
- classify_intent节点检测紧急症状（胸痛、呼吸困难、意识模糊等），触发urgent_reply
- 所有健康建议回复末尾附加免责声明
- 禁止生成具体用药剂量、诊断结论

## 依赖包

```
fastapi>=0.104.0
uvicorn>=0.24.0
langchain>=0.2.0
langgraph>=0.2.0
langchain-openai>=0.1.0
sqlalchemy>=2.0.0
aiosqlite>=0.19.0
pydantic>=2.0.0
pydantic-settings>=2.0.0
python-jose[cryptography]>=3.3.0
passlib[bcrypt]>=1.7.4
httpx>=0.25.0
jieba>=0.42.1
scikit-learn>=1.3.0
python-multipart>=0.0.6
```

## 后续升级路径

1. 加入子Agent（营养、环境、运动）→ 编排层dispatch/aggregate节点启用
2. SQLite → PostgreSQL（改SQLAlchemy连接串）
3. 内存缓存 → Redis
4. 本地TF-IDF → ES dense_vector + BGE-M3
5. 线程池 → Celery异步任务
6. 加入健康档案管理API
7. 加入图片上传/OCR功能
8. 加入前端H5
