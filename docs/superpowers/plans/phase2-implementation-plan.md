# AI健康管家 - 第二阶段完整实施计划

## 1. 现状回顾

### 1.1 MVP已实现
- **后端**：FastAPI + SQLite + LangGraph + DeepSeek
- **Agent**：Health Advisor Agent（主代理）
- **功能**：
  - JWT认证
  - 聊天对话（/api/v1/chat/send）
  - 建议问题（/api/v1/chat/suggestions）
  - 短文本RAG检索
  - 内存管理（短期/长期/档案）

### 1.2 UI原型（3屏）
1. **聊天界面** - 对话、推荐问题、图片上传
2. **健康档案** - 数据卡片、最近记录、导入历史
3. **数据导入** - 文件上传、模板下载、导入记录

### 1.3 架构限制
- **H5应用**：无原生设备访问权限
- **数据输入**：手动录入、文件导入、照片OCR
- **实时性**：HTTP轮询（无WebSocket当前）

---

## 2. 总体演进路线

```
Phase 2.1 ──────────────────────────────────────────────►
  ┌──────────────┬──────────────┬──────────────────┐
  │ 子Agent实现   │ 健康记录管理  │ 前端对接优化      │
  └──────────────┴──────────────┴──────────────────┘

Phase 2.2 ──────────────────────────────────────────────►
  ┌──────────────┬──────────────┬──────────────────┐
  │ 智能导入升级  │ 数据分析可视化│ PWA离线支持       │
  └──────────────┴──────────────┴──────────────────┘

Phase 2.3 ──────────────────────────────────────────────►
  ┌──────────────┬──────────────┬──────────────────┐
  │ 第三方API对接 │ WebSocket   │ 生产环境优化      │
  └──────────────┴──────────────┴──────────────────┘
```

---

## 3. Phase 2.1 详细规划

### 3.1 模块一：子Agent实现（3个专业代理）

#### 3.1.1 Nutrition Agent（营养顾问）

**核心功能**：
| 功能 | 描述 | 输入 | 输出 |
|------|------|------|------|
| 食物分析 | 分析食物营养成分 | 食物名称/照片 | 热量、蛋白质、脂肪、碳水、维生素 |
| 膳食评估 | 评估一日/一餐营养摄入 | 食物列表 | 营养均衡评分、建议 |
| 膳食计划 | 生成个性化食谱 | 目标（减脂/增肌/控糖）、偏好 | 一日三餐方案 |
| 特殊饮食 | 针对特定疾病的饮食建议 | 疾病类型（糖尿病/高血压等） | 饮食禁忌、推荐食物 |

**扩展知识库**（RAG）:
- `nutrition/knowledge_base/food_nutrition.md` - 中国食物成分表数据
- `nutrition/knowledge_base/dietary_guidelines.md` - 膳食指南
- `nutrition/knowledge_base/diabetes_diet.md` - 糖尿病饮食
- `nutrition/knowledge_base/sport_nutrition.md` - 运动营养

**工具集**:
```python
@tool
def calculate_bmr(weight: float, height: float, age: int, gender: str) -> float:
    """计算基础代谢率（Mifflin-St Jeor公式）"""

@tool
def calculate_tdee(bmr: float, activity_level: str) -> float:
    """计算每日总能量消耗"""

@tool
def analyze_meal_nutrition(foods: list[dict]) -> dict:
    """分析一餐的营养构成"""

@tool
def search_food_nutrition(food_name: str) -> dict:
    """查询食物营养成分"""
```

**API端点**:
```
POST /api/v1/agents/nutrition/analyze-food      # 食物分析
POST /api/v1/agents/nutrition/evaluate-meal     # 膳食评估
POST /api/v1/agents/nutrition/generate-plan     # 生成膳食计划
POST /api/v1/agents/nutrition/dietary-advice   # 特殊饮食建议
```

#### 3.1.2 Environment Agent（环境顾问）

**核心功能**：
| 功能 | 描述 | 输入 | 输出 |
|------|------|------|------|
| 空气质量评估 | 分析空气质量对健康的影响 | 城市/定位 | AQI解读、健康建议、敏感人群提醒 |
| 天气健康建议 | 根据天气提供健康建议 | 城市/日期 | 穿衣建议、运动建议、疾病预警 |
| 环境风险预警 | 极端天气/污染预警 | 用户位置 | 预警通知、应对措施 |
| 室内环境优化 | 室内空气质量改善建议 | 室内检测结果 | 通风建议、净化器使用、植物推荐 |

**扩展知识库**:
- `environment/knowledge_base/air_quality.md` - 空气质量与健康
- `environment/knowledge_base/weather_health.md` - 天气与健康
- `environment/knowledge_base/indoor_air.md` - 室内空气质量
- `environment/knowledge_base/allergy_forecast.md` - 过敏源预报

**工具集**:
```python
@tool
def get_air_quality(city: str) -> dict:
    """获取指定城市空气质量数据（对接和风API）"""

@tool
def get_weather_forecast(city: str, days: int = 3) -> dict:
    """获取天气预报"""

@tool
def get_uv_index(city: str) -> dict:
    """获取紫外线指数"""

@tool
def get_pollen_forecast(city: str) -> dict:
    """获取花粉浓度预报（过敏源）"""

@tool
def get_clothing_index(temperature: float, weather: str) -> str:
    """根据温度天气给出穿衣建议"""
```

**第三方API对接**（和风天气）:
```
https://dev.qweather.com/docs/api/
- 实时天气 /weather/now
- 空气质量 /air/now
- 逐日预报 /weather/3d
- 生活指数 /indices/1d
```

**API端点**:
```
POST /api/v1/agents/environment/air-quality     # 空气质量查询
POST /api/v1/agents/environment/weather-health # 天气健康建议
POST /api/v1/agents/environment/risk-alert    # 环境风险预警
POST /api/v1/agents/environment/indoor-air     # 室内空气建议
```

#### 3.1.3 Exercise Agent（运动顾问）

**核心功能**：
| 功能 | 描述 | 输入 | 输出 |
|------|------|------|------|
| 运动能力评估 | 评估用户当前体能水平 | 年龄/性别/体重/运动历史 | 体能等级、运动风险等级 |
| 个性化训练计划 | 生成个性化运动方案 | 目标（减脂/增肌/健康）、时间、场地 | 周训练计划、动作视频 |
| 运动数据分析 | 分析运动记录提供反馈 | 运动类型/时长/强度/心率 | 运动效果评估、改进建议 |
| 运动损伤预防 | 预防运动损伤的建议 | 运动类型/身体部位/症状 | 热身建议、动作纠正、恢复方案 |

**扩展知识库**:
- `exercise/knowledge_base/training_principles.md` - 训练原理
- `exercise/knowledge_base/sports_injuries.md` - 运动损伤
- `exercise/knowledge_base/weight_loss_exercise.md` - 减脂运动
- `exercise/knowledge_base/muscle_building.md` - 增肌训练
- `exercise/knowledge_base/senior_fitness.md` - 中老年健身
- `exercise/knowledge_base/home_workout.md` - 居家锻炼

**工具集**:
```python
@tool
def calculate_bmi(weight: float, height: float) -> dict:
    """计算BMI并给出评价"""

@tool
def calculate_heart_rate_zones(max_hr: int, resting_hr: int) -> dict:
    """计算心率区间"""

@tool
def estimate_vo2max(gender: str, age: int, weight: float, 
                    run_distance: float, run_time: float) -> float:
    """估算最大摄氧量（Cooper公式）"""

@tool
def generate_workout_plan(goal: str, fitness_level: str, 
                         days_per_week: int, time_per_session: int) -> dict:
    """生成训练计划"""

@tool
def calculate_calories_burned(activity: str, duration: int, 
                             weight: float, intensity: str = "moderate") -> float:
    """计算运动消耗热量"""

@tool
def get_exercise_video(exercise_name: str) -> str:
    """获取动作教学视频链接"""
```

**API端点**:
```
POST /api/v1/agents/exercise/assess-fitness       # 体能评估
POST /api/v1/agents/exercise/generate-plan        # 生成训练计划
POST /api/v1/agents/exercise/analyze-workout     # 分析运动数据
POST /api/v1/agents/exercise/injury-prevention   # 损伤预防建议
```

### 3.1.4 子Agent统一架构

所有子Agent遵循统一的架构模式：

```
agents/
├── base.py                    # BaseAgent抽象基类
├── registry.py                # AgentRegistry注册表
├── orchestrator.py            # 多Agent调度器
├── health_advisor/            # 主Agent（已存在）
│   ├── agent.py
│   ├── state.py
│   ├── prompts.py
│   └── nodes/
├── nutrition/                 # 营养顾问Agent（新增）
│   ├── agent.py
│   ├── state.py
│   ├── prompts.py
│   ├── nodes/
│   └── tools/
├── environment/               # 环境顾问Agent（新增）
│   ├── agent.py
│   ├── state.py
│   ├── prompts.py
│   ├── nodes/
│   └── tools/
└── exercise/                  # 运动顾问Agent（新增）
    ├── agent.py
    ├── state.py
    ├── prompts.py
    ├── nodes/
    └── tools/
```

**统一状态定义**（TypedDict）：
```python
class AgentState(TypedDict, total=False):
    # 输入
    user_message: str
    user_id: str
    session_id: str
    attachments: list[dict]
    
    # 上下文（由orchestrator注入）
    user_profile: dict
    chat_history: list[dict]
    parent_agent_context: dict  # 父Agent传递的上下文
    
    # 处理中间结果
    intent: str
    retrieved_knowledge: list[dict]
    tool_calls: list[dict]
    tool_results: list[dict]
    
    # 输出
    response: str
    citations: list[dict]
    suggested_questions: list[str]
    should_escalate: bool  # 是否需要升级给父Agent
    escalation_reason: str
```

**统一Prompt结构**：
```
【系统角色定义】
你是{agent_name}，{agent_description}

【能力范围】
- 能力1：...
- 能力2：...

【知识库范围】
{rag_context}

【可用工具】
{tools_description}

【用户画像】
{user_profile}

【对话历史】
{chat_history}

【父Agent上下文】（如来自Health Advisor的调用）
{parent_context}

【当前请求】
{user_message}

【输出要求】
1. 响应必须专业、准确
2. 引用知识库时需标注[来源: xxx]
3. 超出能力范围时，返回escalate: true并说明原因
4. 输出格式：
   {
     "response": "回复内容",
     "citations": [...],
     "suggested_questions": [...],
     "escalate": false,
     "tool_calls": [...]  // 如需要调用工具
   }
```

**API调用模式**（统一通过Orchestrator）：
```python
# 客户端请求
POST /api/v1/agents/chat
{
    "message": "我今天吃了什么",
    "session_id": "xxx"
}

# Orchestrator处理流程
1. 调用Health Advisor Agent进行意图分析
2. 判断是否需要子Agent协助
3. 如需要，并行调用相应子Agent(s)
4. 整合结果，生成最终回复
5. 返回给客户端

# 子Agent间协作（如果需要）
- Health Advisor 作为主协调者
- 可同时调用 Nutrition + Environment（并行）
- 结果合并后统一回复
```

### 3.1.5 实现优先级

| 子Agent | 优先级 | 价值 | 工作量 | 理由 |
|---------|--------|------|--------|------|
| Nutrition | P1 | 高 | 中 | 用户需求高频，知识库相对独立 |
| Exercise | P2 | 高 | 中 | 健康必备，可与步数数据结合 |
| Environment | P3 | 中 | 低 | 依赖第三方API，相对独立 |

---

## 2. 现状回顾

### 2.1 MVP已实现
- **后端**：FastAPI + SQLite + LangGraph + DeepSeek
- **Agent**：Health Advisor Agent（主代理）
- **功能**：
  - JWT认证
  - 聊天对话（/api/v1/chat/send）
  - 建议问题（/api/v1/chat/suggestions）
  - 短文本RAG检索
  - 内存管理（短期/长期/档案）

### 2.2 UI原型（3屏）
1. **聊天界面** - 对话、推荐问题、图片上传
2. **健康档案** - 数据卡片、最近记录、导入历史
3. **数据导入** - 文件上传、模板下载、导入记录

### 2.3 架构限制
- **H5应用**：无原生设备访问权限
- **数据输入**：手动录入、文件导入、照片OCR
- **实时性**：HTTP轮询（无WebSocket当前）

---

## 3. 总体演进路线

```
Phase 2.1 ──────────────────────────────────────────────►
  ┌──────────────┬──────────────┬──────────────────┐
  │ 子Agent实现   │ 健康记录管理  │ 前端对接优化      │
  └──────────────┴──────────────┴──────────────────┘

Phase 2.2 ──────────────────────────────────────────────►
  ┌──────────────┬──────────────┬──────────────────┐
  │ 智能导入升级  │ 数据分析可视化│ PWA离线支持       │
  └──────────────┴──────────────┴──────────────────┘

Phase 2.3 ──────────────────────────────────────────────►
  ┌──────────────┬──────────────┬──────────────────┐
  │ 第三方API对接 │ WebSocket   │ 生产环境优化      │
  └──────────────┴──────────────┴──────────────────┘
```

---

## 4. Phase 2.1 详细规划

### 4.1 模块一：子Agent实现（3个专业代理）

#### 4.1.1 Nutrition Agent（营养顾问）

**核心功能**：
| 功能 | 描述 | 输入 | 输出 |
|------|------|------|------|
| 食物分析 | 分析食物营养成分 | 食物名称/照片 | 热量、蛋白质、脂肪、碳水、维生素 |
| 膳食评估 | 评估一日/一餐营养摄入 | 食物列表 | 营养均衡评分、建议 |
| 膳食计划 | 生成个性化食谱 | 目标（减脂/增肌/健康）、时间、场地 | 周训练计划、动作视频 |
| 运动损伤预防 | 预防运动损伤的建议 | 运动类型/身体部位/症状 | 热身建议、动作纠正、恢复方案 |

**扩展知识库**:
- `exercise/knowledge_base/training_principles.md` - 训练原理
- `exercise/knowledge_base/sports_injuries.md` - 运动损伤
- `exercise/knowledge_base/weight_loss_exercise.md` - 减脂运动
- `exercise/knowledge_base/muscle_building.md` - 增肌训练
- `exercise/knowledge_base/senior_fitness.md` - 中老年健身
- `exercise/knowledge_base/home_workout.md` - 居家锻炼

**工具集**:
```python
@tool
def calculate_bmi(weight: float, height: float) -> dict:
    """计算BMI并给出评价"""

@tool
def calculate_heart_rate_zones(max_hr: int, resting_hr: int) -> dict:
    """计算心率区间"""

@tool
def estimate_vo2max(gender: str, age: int, weight: float, 
                    run_distance: float, run_time: float) -> float:
    """估算最大摄氧量（Cooper公式）"""

@tool
def generate_workout_plan(goal: str, fitness_level: str, 
                         days_per_week: int, time_per_session: int) -> dict:
    """生成训练计划"""

@tool
def calculate_calories_burned(activity: str, duration: int, 
                             weight: float, intensity: str = "moderate") -> float:
    """计算运动消耗热量"""

@tool
def get_exercise_video(exercise_name: str) -> str:
    """获取动作教学视频链接"""
```

**API端点**:
```
POST /api/v1/agents/exercise/assess-fitness       # 体能评估
POST /api/v1/agents/exercise/generate-plan        # 生成训练计划
POST /api/v1/agents/exercise/analyze-workout     # 分析运动数据
POST /api/v1/agents/exercise/injury-prevention   # 损伤预防建议
```

#### 4.1.4 子Agent统一架构

所有子Agent遵循统一的架构模式：

```
agents/
├── base.py                    # BaseAgent抽象基类
├── registry.py                # AgentRegistry注册表
├── orchestrator.py            # 多Agent调度器
├── health_advisor/            # 主Agent（已存在）
│   ├── agent.py
│   ├── state.py
│   ├── prompts.py
│   └── nodes/
├── nutrition/                 # 营养顾问Agent（新增）
│   ├── agent.py
│   ├── state.py
│   ├── prompts.py
│   ├── nodes/
│   └── tools/
├── environment/               # 环境顾问Agent（新增）
│   ├── agent.py
│   ├── state.py
│   ├── prompts.py
│   ├── nodes/
│   └── tools/
└── exercise/                  # 运动顾问Agent（新增）
    ├── agent.py
    ├── state.py
    ├── prompts.py
    ├── nodes/
    └── tools/
```

**统一状态定义**（TypedDict）：
```python
class AgentState(TypedDict, total=False):
    # 输入
    user_message: str
    user_id: str
    session_id: str
    attachments: list[dict]
    
    # 上下文（由orchestrator注入）
    user_profile: dict
    chat_history: list[dict]
    parent_agent_context: dict  # 父Agent传递的上下文
    
    # 处理中间结果
    intent: str
    retrieved_knowledge: list[dict]
    tool_calls: list[dict]
    tool_results: list[dict]
    
    # 输出
    response: str
    citations: list[dict]
    suggested_questions: list[str]
    should_escalate: bool  # 是否需要升级给父Agent
    escalation_reason: str
```

**统一Prompt结构**：
```
【系统角色定义】
你是{agent_name}，{agent_description}

【能力范围】
- 能力1：...
- 能力2：...

【知识库范围】
{rag_context}

【可用工具】
{tools_description}

【用户画像】
{user_profile}

【对话历史】
{chat_history}

【父Agent上下文】（如来自Health Advisor的调用）
{parent_context}

【当前请求】
{user_message}

【输出要求】
1. 响应必须专业、准确
2. 引用知识库时需标注[来源: xxx]
3. 超出能力范围时，返回escalate: true并说明原因
4. 输出格式：
   {
     "response": "回复内容",
     "citations": [...],
     "suggested_questions": [...],
     "escalate": false,
     "tool_calls": [...]  // 如需要调用工具
   }
```

**API调用模式**（统一通过Orchestrator）：
```python
# 客户端请求
POST /api/v1/agents/chat
{
    "message": "我今天吃了什么",
    "session_id": "xxx"
}

# Orchestrator处理流程
1. 调用Health Advisor Agent进行意图分析
2. 判断是否需要子Agent协助
3. 如需要，并行调用相应子Agent(s)
4. 整合结果，生成最终回复
5. 返回给客户端

# 子Agent间协作（如果需要）
- Health Advisor 作为主协调者
- 可同时调用 Nutrition + Environment（并行）
- 结果合并后统一回复
```

### 3.1.5 实现优先级

| 子Agent | 优先级 | 价值 | 工作量 | 理由 |
|---------|--------|------|--------|------|
| Nutrition | P1 | 高 | 中 | 用户需求高频，知识库相对独立 |
| Exercise | P2 | 高 | 中 | 健康必备，可与步数数据结合 |
| Environment | P3 | 中 | 低 | 依赖第三方API，相对独立 |

---

## 5. 附录

### A. 技术栈确认

| 层级 | 技术 | 版本 | 说明 |
|------|------|------|------|
| 后端框架 | FastAPI | 0.100+ | 异步API框架 |
| ORM | SQLAlchemy | 2.0+ | 异步数据库操作 |
| 数据库 | SQLite | 3.39+ | 开发环境（生产迁移PostgreSQL） |
| 缓存 | Redis | 7.0+ | 分布式缓存、Session存储 |
| 消息队列 | Celery | 5.3+ | 异步任务处理 |
| AI框架 | LangGraph | 0.0.50+ | Agent编排 |
| LLM | DeepSeek | API | 主要语言模型 |
| 前端 | H5/PWA | - | 响应式Web应用 |

### B. 数据流图

```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│   H5前端     │────▶│  Nginx      │────▶│  FastAPI    │
│  (PWA)      │◀────│  (反向代理)  │◀────│  (API服务)   │
└─────────────┘     └─────────────┘     └──────┬──────┘
                                                │
                    ┌──────────────────────────┼──────────┐
                    │                          │          │
              ┌─────▼─────┐              ┌──────▼────┐ ┌───▼────┐
              │ LangGraph │              │  SQLite   │ │ Redis  │
              │  (Agent)  │              │ (主数据)   │ │(缓存)  │
              └─────┬─────┘              └───────────┘ └────────┘
                    │
       ┌────────────┼────────────┐
       │            │            │
  ┌────▼────┐ ┌────▼────┐ ┌────▼────┐
  │Nutrition│ │Exercise │ │Environ- │
  │ Agent   │ │ Agent   │ │ment     │
  └─────────┘ └─────────┘ │ Agent   │
                          └─────────┘
```

### C. 风险与应对

| 风险 | 影响 | 概率 | 应对措施 |
|------|------|------|----------|
| LLM API不稳定 | 高 | 中 | 实现fallback机制，缓存常见回答 |
| 数据隐私合规 | 高 | 中 | 数据加密，本地优先存储，合规审计 |
| H5性能限制 | 中 | 高 | PWA离线缓存，懒加载，虚拟列表 |
| 第三方API限制 | 中 | 中 | 多供应商策略，本地数据缓存 |

---

**文档版本**: v1.0  
**最后更新**: 2026-04-15  
**状态**: 待评审