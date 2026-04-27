# AI健康管家 - 多模态智能健康管理Agent系统
## 技术方案文档 - 概要设计

## 目录
1. [项目概述](#1-项目概述)
2. [系统架构设计](#2-系统架构设计)
3. [核心Agent体系](#3-核心agent体系)
4. [关键技术模块](#4-关键技术模块)
5. [数据架构设计](#5-数据架构设计)
6. [技术选型](#6-技术选型)
7. [接口概要设计](#7-接口概要设计)
8. [安全性设计](#8-安全性设计)
9. [非功能性需求](#9-非功能性需求)
10. [项目实施计划](#10-项目实施计划)
11. [评估指标](#11-评估指标)

---

## 1. 项目概述

### 1.1 项目背景

#### 行业背景
随着人们健康意识的提升和移动互联网的普及,健康管理类应用市场快速增长。然而,现有产品存在以下问题:
- **信息孤岛**: 健康数据分散在多个应用中,缺乏统一分析
- **专业性不足**: 大多数应用仅提供数据记录,缺乏专业建议
- **个性化缺失**: 千篇一律的健康建议,无法满足个体差异

### 1.2 项目目标

构建一个**多模态交互、记忆驱动**的智能健康管理Agent系统,实现:

#### 核心目标
- **智能化健康咨询**: 7×24小时AI健康顾问,提供专业建议
- **个性化健康管理**: 基于用户画像和历史数据,提供定制化服务
- **多模态数据理解**: 支持文本、图片等多种输入
- **数据安全**: 用户数据安全存储，遵循最佳实践

#### 技术目标
- **多Agent协作**: 构建5+专业Agent,实现领域专精和协同工作
- **记忆系统**: 三级记忆架构,支持长期用户建模
- **RAG增强**: 权威医学知识库,解决LLM幻觉问题
- **工具编排**: 动态调用外部API,实现实时环境感知

### 1.3 应用价值

#### 用户价值
- **即时咨询**: 随时获取健康建议,无需预约等待
- **个性化服务**: Agent记住用户习惯和健康状况,提供定制建议
- **营养管理**: 拍照即可获取食物营养分析,降低健康饮食门槛
- **环境感知**: 实时空气质量、天气预警,保护健康

### 1.4 项目特色

| 特色 | 描述 | 优势 |
|------|------|------|
| **多Agent协作** | 主从式架构,专业Agent分工协作 | 领域专精,避免单一模型能力不足 |
| **记忆驱动** | 三级记忆系统,长期用户建模 | 个性化服务,提升用户粘性 |
| **多模态能力** | 图片+文本理解 | 降低使用门槛,提升体验 |
| **RAG增强** | 权威医学知识库,带引用回答 | 提升专业性,解决幻觉问题 |


### 1.5 UI设计  
![UI图](pics/UI_1.png)

功能介绍：  

- 用户可以上传自己的健康数据，例如运动数据、睡眠数据、心率数据。
- 用户可以查看健康档案，也就是之前上传的健康数据。
- 用户可以在AI健康助手聊天框里发起聊天，提供个性化的建议。

---

## 2. 系统架构设计

### 2.1 整体架构

系统采用**前后端分离 + 多Agent协作**的架构设计:

```
┌──────────────────────────────────────────────────────────────────────────────┐
│                          AI健康管家系统架构                                    │
└──────────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────────┐
│                        用户交互层 (H5 Web)                                   │
│  ┌─────────────────────────────────────────────────────────────────────────┐ │
│  │                        聊天界面 (Chat UI)                                │ │
│  │  ┌─────────────────────────────────────────────────────────────────────┐ │
│  │  │ 消息展示区 (文字/图片/推荐问题)                                    │ │
│  │  │  - 用户消息                                                         │ │
│  │  │  - Agent回复                                                        │ │
│  │  │  - 图片消息                                                         │ │
│  │  │  - 推荐问题卡片                                                     │ │
│  │  └─────────────────────────────────────────────────────────────────────┘ │
│  │  ┌─────────────────────────────────────────────────────────────────────┐ │
│  │  │ 输入区域                                                            │ │
│  │  │  [文字输入框]  [图片上传按钮]  [发送按钮]                            │ │
│  │  └─────────────────────────────────────────────────────────────────────┘ │
│  └─────────────────────────────────────────────────────────────────────────┘ │
│  ┌─────────────────────────────────────────────────────────────────────────┐ │
│  │                       健康档案管理                                        │ │
│  │  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐  ┌────────────────┐   │ │
│  │  │ 运动数据    │  │ 睡眠数据    │  │ 心率数据    │  │ 数据导入       │   │ │
│  │  │ (步数/里程) │  │ (时长/质量) │  │ (静息/运动) │  │ (CSV/JSON)    │   │ │
│  │  └─────────────┘  └─────────────┘  └─────────────┘  └────────────────┘   │ │
│  └─────────────────────────────────────────────────────────────────────────┘ │
│                        Vue 3 + TypeScript + Element Plus                      │
└─────────────────────────────────────────────────────────────────────────────┘
                                    ↓ HTTPS
┌─────────────────────────────────────────────────────────────────────────────┐
│                          API Gateway层                                        │
│  ┌────────────────────────────────────────────────────────────────────────┐ │
│  │  FastAPI + Rate Limiting + JWT Auth + CORS + 依赖注入                   │ │
│  └────────────────────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────────────────┘
                                    ↓
┌─────────────────────────────────────────────────────────────────────────────┐
│                      Agent编排层 (Orchestration)                              │
│  ┌────────────────────────────────────────────────────────────────────────┐ │
│  │                    AgentOrchestrator (主控器)                           │ │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────────────────────┐  │ │
│  │  │ 任务规划     │  │ 状态管理     │  │ Agent调度与结果聚合          │  │ │
│  │  │(Task Planner)│  │(State Mgmt)  │  │(Agent Dispatch & Aggregation)│  │ │
│  │  └──────────────┘  └──────────────┘  └──────────────────────────────┘  │ │
│  └────────────────────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────────────────┘
                                    ↓
┌─────────────────────────────────────────────────────────────────────────────┐
│                        专业Agent集群                                          │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐  ┌──────────────────┐   │
│  │健康顾问Agent│  │营养分析Agent│  │环境感知Agent│  │运动规划Agent     │   │
│  │ (Advisor)   │  │ (Nutrition) │  │(Environment)│  │ (Exercise)       │   │
│  │  主控制器   │  │  食物识别   │  │ 空气质量等  │  │  运动建议        │   │
│  └─────────────┘  └─────────────┘  └─────────────┘  └──────────────────┘   │
│         ↓                  ↓                  ↓                  ↓          │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐  ┌──────────────────┐   │
│  │记忆系统     │  │ 工具调用    │  │ LLM Provider│  │ RAG检索系统      │   │
│  │(Memory Sys) │  │(Tool Call)  │  │ (DeepSeek)  │  │(ES+知识库) │   │
│  └─────────────┘  └─────────────┘  └─────────────┘  └──────────────────┘   │
└─────────────────────────────────────────────────────────────────────────────┘
                                    ↓
┌─────────────────────────────────────────────────────────────────────────────┐
│                          工具调用层                                           │
│  ┌────────────┐  ┌────────────┐  ┌────────────┐  ┌────────────────────┐    │
│  │OCR识别     │  │营养数据库  │  │空气质量API │  │ 更多工具...        │    │
│  │(Tesseract) │  │(ES)        │  │ (OpenAQ)   │  │                    │    │
│  └────────────┘  └────────────┘  └────────────┘  └────────────────────┘    │
│  ┌────────────┐  ┌────────────┐  ┌────────────┐  ┌────────────────────┐    │
│  └────────────┘  └────────────┘  └────────────┘  └────────────────────┘    │
└─────────────────────────────────────────────────────────────────────────────┘
                                    ↓
┌─────────────────────────────────────────────────────────────────────────────┐
│                          数据存储层                                           │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  ┌────────────────┐  │
│  │ 向量数据库   │  │ 关系数据库   │  │ 缓存存储     │  │ 文件存储       │  │
│  │ (ES)   │  │ (PostgreSQL) │  │ (Redis)      │  │ (MinIO/OSS)    │  │
│  │ 记忆/知识库  │  │ 用户/配置/健康数据 │  │ 会话缓存     │  │ 图片/文档        │  │
│  └──────────────┘  └──────────────┘  └──────────────┘  └────────────────┘  │
└─────────────────────────────────────────────────────────────────────────────┘
```

### 2.2 架构设计原则

#### 2.2.1 多Agent协作原则
**设计理念**: 编排层 + 专业Agent分工协作

**层次分工**:
- **Agent编排层(AgentOrchestrator)**: 负责意图识别、任务规划、Agent调度与结果聚合,是系统的流程控制中心,基于LangGraph实现状态机和工作流编排
- **健康顾问Agent(主Agent)**: 作为默认的对话Agent,负责通用健康咨询、上下文管理和对话生成;当任务涉及专业领域时,由编排层将子任务分发给对应的子Agent
- **子Agent**: 各自专注于特定领域(营养、环境、运动),接收编排层分发的子任务并返回结果

**协作模式**:
- **串行执行**: 按任务依赖关系顺序执行Agent
- **并行执行**: 独立任务可并行执行多个Agent
- **结果聚合**: 编排层整合所有Agent结果,由健康顾问Agent生成统一回复

#### 2.2.2 可扩展性原则
**设计目标**: 支持新Agent、新工具、新数据源的快速接入

**实现机制**:
- **插件化设计**: Agent和工具通过注册中心动态加载
- **统一接口**: 所有Agent实现统一接口(BaseAgent)
- **配置驱动**: 新Agent通过配置文件定义,无需修改核心代码

### 2.3 整体业务流程

```
┌──────────────────────────────────────────────────────────────────────────────┐
│                          完整业务流程图                                        │
└──────────────────────────────────────────────────────────────────────────────┘

                                    【用户输入】
                                         │
                    ┌────────────────────┼────────────────────┐
                    │                    │                    │
              文本消息              图片上传            健康档案导入
                    │                    │                    │
                    └────────────────────┼────────────────────┘
                                         ↓
                              ┌─────────────────────┐
                              │   用户交互层(H5)    │
                              │  - Vue 3 + TS       │
                              │  - 聊天/档案/导入   │
                              └─────────────────────┘
                                         │
                                         ↓ HTTPS
                          ┌──────────────────────────┐
                          │   API Gateway层 (FastAPI)│
                          │  - JWT身份认证           │
                          │  - 限流防刷              │
                          │  - 请求验证/依赖注入      │
                          └──────────────────────────┘
                                         │
                                         ↓
                          ┌──────────────────────────┐
                          │   Agent编排层            │
                          │  ┌────────────────────┐  │
                          │  │ 1. 意图识别        │  │
                          │  │ 2. 任务规划        │  │
                          │  │ 3. Agent调度       │  │
                          │  └────────────────────┘  │
                          └──────────────────────────┘
                                         │
                    ┌────────────────────┴────────────────────┐
                    │                                         │
            【主流程】                                  【辅助流程】
                    │                                         │
                    ↓                                         ├→ 健康问答
      ┌─────────────────────────────┐                         │
      │   健康顾问Agent (主控)      │                         ├→ 数据统计
      │  ┌───────────────────────┐  │                         │
      │  │ 1. 理解用户意图       │  │                         └→ 设置管理
      │  │ 2. 检索历史记忆       │  │
      │  │ 3. 规划执行流程       │  │
      │  │ 4. 协调子Agent        │  │
      │  │ 5. 聚合生成回复       │  │
      │  └───────────────────────┘  │
      └─────────────────────────────┘
                    │
        ┌───────────┼───────────┬─────────────┐
        │           │           │             │
        ↓           ↓           ↓             ↓
   ┌─────────┐ ┌─────────┐ ┌─────────┐ ┌──────────┐
   │营养Agent│ │环境Agent│ │运动Agent│ │记忆Agent │
   │ 食物识别│ │空气质量│ │运动推荐│ │画像管理  │
   └─────────┘ └─────────┘ └─────────┘ └──────────┘
        │           │           │             │
        │           │           │             │
        ↓           ↓           ↓             ↓
   ┌─────────────────────────────────────────────────┐
   │              工具调用层 (Tool Layer)             │
   ├─────────────────────────────────────────────────┤
   │ • OCR工具: pytesseract图片文字识别              │
   │ • 营养数据库: Elasticsearch全文搜索              │
   │ • 空气质量API: OpenAQ实时数据                  │
   │ • 天气API: OpenWeatherMap                      │
   │ • 交通API: TomTom(通勤时长/空气质量预警)      │
   └─────────────────────────────────────────────────┘
                         │
                         ↓
   ┌─────────────────────────────────────────────────┐
   │              数据存储层 (Data Layer)             │
   ├─────────────────────────────────────────────────┤
   │ • ES(向量库): 记忆存储、知识检索          │
   │ • PostgreSQL: 用户配置、系统数据、健康档案        │
   │ • Redis: 会话状态、缓存、用户画像               │
   │ • Elasticsearch: 营养数据全文搜索               │
   │ • MinIO/OSS: 图片文件存储                       │
   └─────────────────────────────────────────────────┘
                         │
        ┌────────────────┼────────────────┐
        │                │                │
        ↓                ↓                ↓
   ┌─────────┐     ┌──────────┐    ┌──────────┐
   │记忆检索 │     │工具结果  │    │LLM推理   │
   │结果返回 │     │返回      │    │生成回复  │
   └─────────┘     └──────────┘    └──────────┘
        │                │                │
        └────────────────┼────────────────┘
                         ↓
                ┌─────────────────────┐
                │   健康顾问Agent     │
                │   结果聚合与推理    │
                └─────────────────────┘
                         │
                         ↓
                ┌─────────────────────┐
                │  生成个性化建议     │
                │  - 结合用户画像     │
                │  - 引用知识库       │
                │  - 标注可信度       │
                └─────────────────────┘
                         │
                         ↓
              ┌──────────────────────┐
              │   Agent编排层        │
              │  格式化最终响应      │
              └──────────────────────┘
                         │
                         ↓
                ┌─────────────────────┐
                │   用户交互层展示    │
                │  ┌───────────────┐  │
                │  │ • 对话消息    │  │
                │  │ • 结构化数据  │  │
                │  │ • 健康建议    │  │
                │  │ • 可视化图表  │  │
                │  └───────────────┘  │
                └─────────────────────┘
                         │
                         ↓
                  【用户查看反馈】
                         │
          ┌──────────────┼──────────────┐
          │              │              │
      继续对话        满意结束       不满意反馈
          │              │              │
          ↓              ↓              ↓
    ┌──────────┐  ┌──────────┐  ┌──────────┐
    │ 更新上下文│  │ 保存记忆 │  │ 记录反馈 │
    │ 继续交互  │  │ 更新画像 │  │ 优化Agent│
    └──────────┘  └──────────┘  └──────────┘
                         │
                         ↓
                【持续学习 & 模型优化】
```

---

## 3. 核心Agent体系

### 3.1 Agent整体架构

```
┌──────────────────────────────────────────────────────────────┐
│                    Agent体系架构                              │
└──────────────────────────────────────────────────────────────┘

                         ┌──────────────────┐
                         │  用户请求入口    │
                         └────────┬─────────┘
                                  ↓
                    ┌─────────────────────────┐
                    │  AgentOrchestrator      │
                    │  (编排层 - 主控器)      │
                    │  • 任务规划             │
                    │  • Agent调度            │
                    │  • 结果聚合             │
                    └────────────┬────────────┘
                                 │
                ┌────────────────┼────────────────┐
                │                │                │
                ↓                ↓                ↓
     ┌──────────────────┐ ┌──────────────┐ ┌──────────────┐
     │健康顾问Agent     │ │营养分析Agent │ │环境感知Agent │
     │(HealthAdvisor)   │ │(Nutrition)   │ │(Environment) │
     │【主Agent】       │ │【子Agent】   │ │【子Agent】   │
     ├──────────────────┤ ├──────────────┤ ├──────────────┤
     │• 意图理解        │ │• 食物识别    │ │• 空气质量    │
     │• 任务规划        │ │• 营养计算    │ │• 天气影响    │
     │• 结果整合        │ │• 饮食建议    │ │• 交通影响    │
     │• 对话管理        │ │• 用户偏好    │ │• 交通影响    │
     └──────────────────┘ └──────────────┘ └──────────────┘
                │                │                │
                │                ↓                │
                │    ┌──────────────────────┐    │
                │    │运动规划Agent         │    │
                │    │(Exercise)            │    │
                │    │【子Agent】           │    │
                │    ├──────────────────────┤    │
                │    │• 运动推荐            │    │
                │    │• 计划生成            │    │
                │    │• 数据分析            │    │
                │    └──────────────────────┘    │
                │                                 │
                └────────────────┬────────────────┘
                                 ↓
                    ┌─────────────────────────┐
                    │  共享基础设施层         │
                    ├─────────────────────────┤
                    │ • MemorySystem(记忆)    │
                    │ • ToolRegistry(工具)    │
                    │ • RAG System(检索)      │
                    │ • LLM Provider(LLM)     │
                    └─────────────────────────┘
```

### 3.2 各Agent职责定位

#### 3.2.1 健康顾问Agent (HealthAdvisor Agent) - 主Agent

**职责定位**: 系统默认对话Agent,负责通用健康咨询、上下文管理、对话生成;复杂任务由编排层协调子Agent后,由本Agent整合结果生成最终回复

##### 3.2.1.1 核心能力

| 能力 | 说明 | 触发条件 |
|------|------|---------|
| **通用健康咨询** | 处理不需要专业子Agent介入的一般性健康问题 | 意图为健康问答且不涉及营养/环境/运动专业领域 |
| **上下文管理** | 维护对话上下文,理解指代和隐含意图 | 每轮对话自动执行 |
| **结果整合** | 整合编排层返回的多个子Agent结果,生成统一回复 | 编排层调度了子Agent时 |
| **对话生成** | 结合用户画像和记忆,生成个性化回复 | 每轮对话的最终输出 |
| **危险症状识别** | 识别紧急健康状况,优先提示就医 | 用户描述胸痛、呼吸困难等紧急症状 |

##### 3.2.1.2 LangGraph状态机设计

健康顾问Agent基于LangGraph实现,核心是一个状态图(StateGraph),定义了从接收用户输入到生成回复的完整流程。

**State定义**:

```python
from typing import TypedDict, Annotated, Literal
from langgraph.graph import StateGraph, END

class HealthAdvisorState(TypedDict):
    # 输入
    user_message: str                    # 用户消息
    attachments: list[dict]              # 附件(图片等)
    session_id: str                      # 会话ID
    user_id: str                         # 用户ID

    # 上下文
    user_profile: dict                   # 用户画像(从Redis/PG加载)
    chat_history: list[dict]             # 短期记忆(最近10轮)
    relevant_memories: list[dict]        # 中长期记忆检索结果
    rag_context: list[dict]              # RAG知识库检索结果

    # 中间状态
    intent: str                          # 识别的意图
    safety_flag: str | None              # 安全标记(urgent/disclaimer/None)
    sub_agent_tasks: list[dict]          # 需要分发给子Agent的任务
    sub_agent_results: list[dict]        # 子Agent返回的结果

    # 输出
    response: str                        # 最终回复
    citations: list[dict]                # 引用来源
    suggested_questions: list[str]       # 推荐追问
```

**状态图流程**:

```
┌─────────────────────────────────────────────────────────────┐
│              HealthAdvisor Agent 状态图                       │
└─────────────────────────────────────────────────────────────┘

                    ┌──────────────┐
                    │  START       │
                    └──────┬───────┘
                           ↓
                ┌────────────────────┐
                │  load_context      │
                │  加载用户画像       │
                │  加载短期记忆       │
                │  检索中长期记忆     │
                └────────┬───────────┘
                         ↓
                ┌────────────────────┐
                │  classify_intent   │
                │  意图识别+安全检查  │
                └────────┬───────────┘
                         ↓
                ┌────────────────────┐
                │  safety_check      │◄─── 条件路由
                │  (条件节点)         │
                └────────┬───────────┘
                    ┌────┴────┐
                    ↓         ↓
            safety_flag    safety_flag
            == "urgent"    == None
                    │         │
                    ↓         ↓
          ┌──────────────┐  ┌────────────────────┐
          │ urgent_reply │  │ route_by_intent    │
          │ 紧急就医提示  │  │ (条件节点)          │
          └──────┬───────┘  └────────┬───────────┘
                 │              ┌────┴────────┐
                 │              ↓             ↓
                 │     intent需要         intent为
                 │     子Agent协作        通用健康问答
                 │              │             │
                 │              ↓             ↓
                 │   ┌──────────────┐  ┌──────────────────┐
                 │   │ dispatch     │  │ rag_retrieve     │
                 │   │ 编排层调度    │  │ RAG知识库检索     │
                 │   │ 子Agent      │  └────────┬─────────┘
                 │   └──────┬───────┘           │
                 │          ↓                   │
                 │   ┌──────────────┐           │
                 │   │ aggregate    │           │
                 │   │ 聚合子Agent  │           │
                 │   │ 结果         │           │
                 │   └──────┬───────┘           │
                 │          │                   │
                 │          └─────────┬─────────┘
                 │                    ↓
                 │         ┌──────────────────┐
                 │         │ generate_reply   │
                 │         │ LLM生成最终回复   │
                 │         │ (结合画像+记忆    │
                 │         │  +RAG/子Agent结果)│
                 │         └────────┬─────────┘
                 │                  ↓
                 │         ┌──────────────────┐
                 │         │ post_process     │
                 │         │ 添加免责声明      │
                 │         │ 生成推荐追问      │
                 │         │ 异步触发画像提取   │
                 │         └────────┬─────────┘
                 │                  │
                 └──────────┬───────┘
                            ↓
                     ┌────────────┐
                     │    END     │
                     └────────────┘
```

**LangGraph代码结构**:

```python
from langgraph.graph import StateGraph, END

def build_health_advisor_graph():
    graph = StateGraph(HealthAdvisorState)

    # 添加节点
    graph.add_node("load_context", load_context_node)
    graph.add_node("classify_intent", classify_intent_node)
    graph.add_node("urgent_reply", urgent_reply_node)
    graph.add_node("dispatch", dispatch_sub_agents_node)
    graph.add_node("aggregate", aggregate_results_node)
    graph.add_node("rag_retrieve", rag_retrieve_node)
    graph.add_node("generate_reply", generate_reply_node)
    graph.add_node("post_process", post_process_node)

    # 定义边
    graph.set_entry_point("load_context")
    graph.add_edge("load_context", "classify_intent")

    # 安全检查条件路由
    graph.add_conditional_edges(
        "classify_intent",
        safety_router,  # safety_flag == "urgent" → urgent_reply, 否则 → route_by_intent
        {
            "urgent": "urgent_reply",
            "normal": "rag_retrieve",
            "need_sub_agents": "dispatch",
        }
    )

    graph.add_edge("urgent_reply", "post_process")
    graph.add_edge("dispatch", "aggregate")
    graph.add_edge("aggregate", "generate_reply")
    graph.add_edge("rag_retrieve", "generate_reply")
    graph.add_edge("generate_reply", "post_process")
    graph.add_edge("post_process", END)

    return graph.compile()
```

##### 3.2.1.3 各节点详细设计

**1. load_context — 上下文加载**

| 操作 | 数据源 | 说明 |
|------|--------|------|
| 加载用户画像 | Redis → PostgreSQL | 优先读缓存,未命中查库 |
| 加载短期记忆 | Redis | 当前会话最近10轮对话 |
| 检索中长期记忆 | Elasticsearch | 将用户消息向量化,检索Top-5相关记忆 |

**2. classify_intent — 意图识别 + 安全检查**

通过LLM对用户消息进行意图分类,同时检测是否包含紧急症状。

```python
INTENT_CLASSIFY_PROMPT = """
你是一个健康意图分类器。请分析用户消息,返回JSON:

用户画像摘要: {profile_summary}
对话历史: {chat_history}
用户消息: {user_message}

返回格式:
{{
  "intent": "general_health | nutrition | environment | exercise | multi_domain",
  "safety_flag": "urgent | null",
  "sub_intents": ["nutrition_analysis", "air_quality", ...],
  "reasoning": "分类理由"
}}

安全规则:
- 用户描述胸痛、呼吸困难、意识模糊、大量出血、剧烈头痛、
  疑似中风(口歪眼斜/肢体无力)等症状时,safety_flag必须为"urgent"
"""
```

**意图到路由的映射**:

| intent | safety_flag | 路由目标 |
|--------|-------------|---------|
| * | urgent | urgent_reply(紧急就医提示) |
| general_health | null | rag_retrieve → generate_reply |
| nutrition | null | dispatch(营养Agent) |
| environment | null | dispatch(环境Agent) |
| exercise | null | dispatch(运动Agent) |
| multi_domain | null | dispatch(多个子Agent并行) |

**3. urgent_reply — 紧急就医提示**

当检测到紧急症状时,跳过所有子Agent调用,直接生成就医提示:

```python
URGENT_REPLY_TEMPLATE = """
⚠️ 您描述的症状可能需要紧急医疗关注。

建议您:
1. 立即拨打120急救电话或前往最近的医院急诊
2. 在等待救援期间保持冷静,避免剧烈活动
3. 如有同伴,请告知他们您的情况

⚠️ AI健康管家无法替代专业医疗诊断,紧急情况请务必就医。
"""
```

**4. dispatch — 子Agent调度**

将识别出的子意图封装为任务,交给编排层(AgentOrchestrator)调度:

```python
async def dispatch_sub_agents_node(state: HealthAdvisorState) -> dict:
    tasks = []
    for sub_intent in state["sub_intents"]:
        tasks.append({
            "agent": INTENT_TO_AGENT[sub_intent],  # e.g. "nutrition" → NutritionAgent
            "payload": {
                "user_message": state["user_message"],
                "attachments": state["attachments"],
                "user_profile": state["user_profile"],
            }
        })
    # 编排层并行调度,等待所有结果返回
    results = await orchestrator.dispatch(tasks)
    return {"sub_agent_results": results}
```

**5. rag_retrieve — RAG知识库检索**

对于通用健康问答,从知识库中检索相关文档片段:

| 步骤 | 说明 |
|------|------|
| 查询改写 | LLM将对话式问题改写为检索友好的查询 |
| 向量检索 | BGE-M3向量化 → ES knn检索Top-10 |
| 重排序 | 基于相关性对结果重排序,取Top-5 |
| 上下文构建 | 将检索结果拼接为带引用标记的上下文 |

**6. generate_reply — 回复生成**

核心节点,调用LLM生成最终回复:

```python
GENERATE_REPLY_PROMPT = """
你是AI健康管家,一个专业、温暖的健康顾问。

## 用户画像
{user_profile_summary}

## 相关记忆
{relevant_memories}

## 知识库参考(如有)
{rag_context}

## 子Agent分析结果(如有)
{sub_agent_results}

## 对话历史
{chat_history}

## 当前用户消息
{user_message}

请基于以上信息生成回复,要求:
1. 结合用户画像提供个性化建议(注意过敏原、慢性病等)
2. 如有知识库参考,在回复中标注引用来源 [来源: xxx]
3. 如有子Agent结果,将多个结果自然整合为连贯回复
4. 语气专业但亲切,避免过于生硬的医学术语
5. 不提供具体用药剂量建议,涉及用药请建议咨询医生

返回JSON:
{{
  "response": "回复正文",
  "citations": [{{"source": "来源名", "content": "引用内容"}}],
  "suggested_questions": ["推荐追问1", "推荐追问2", "推荐追问3"]
}}
"""
```

**7. post_process — 后处理**

| 操作 | 说明 |
|------|------|
| 免责声明 | 涉及健康建议的回复末尾附加免责提示 |
| 推荐追问 | 基于当前对话上下文生成3个推荐追问 |
| 画像提取 | 异步触发Celery任务,从本轮对话提取用户画像更新 |
| 记忆写入 | 将本轮对话写入短期记忆(Redis),重要信息写入中长期记忆(ES) |

##### 3.2.1.4 工具注册

健康顾问Agent自身注册的工具(通过LangChain Tool定义):

| 工具名 | 功能 | 调用场景 |
|--------|------|---------|
| `search_knowledge_base` | RAG知识库检索 | 需要权威医学知识支撑回答时 |
| `get_user_profile` | 获取用户画像 | 需要了解用户健康背景时 |
| `search_memory` | 检索中长期记忆 | 需要回忆用户历史信息时 |
| `get_health_records` | 查询健康档案数据 | 用户询问自己的运动/睡眠/心率数据时 |

##### 3.2.1.5 回复示例

**场景: 用户有高血压,询问饮食建议**

```
用户: "最近血压有点高,饮食上要注意什么?"

Agent内部流程:
1. load_context → 画像显示: 高血压病史,服用氨氯地平,低钠饮食限制
2. classify_intent → intent: general_health, safety_flag: null
3. rag_retrieve → 检索到《中国高血压防治指南》相关片段
4. generate_reply → 结合画像+RAG生成个性化回复

回复:
"根据您的情况,血压管理在饮食上有几个关键点:

1. **控制钠盐摄入**: 每日食盐不超过5g,您目前已在执行低钠饮食,
   继续保持。注意酱油、腌制食品等隐性盐。
2. **增加钾摄入**: 多吃香蕉、菠菜、红薯等富钾食物,有助于平衡钠的影响。
3. **DASH饮食模式**: 多蔬果、全谷物、低脂乳制品,减少红肉和甜食。
4. **限制酒精**: 您偶尔饮酒,建议尽量减少,酒精会升高血压。

考虑到您正在服用降压药,饮食调整如有疑问建议咨询主治医生。
[来源: 中国高血压防治指南(2024修订版)]

💡 以上建议仅供参考,不能替代专业医疗诊断。"
```

#### 3.2.2 营养分析Agent (Nutrition Agent) - 子Agent

**职责定位**: 食物识别、营养成分计算、饮食建议生成

##### 3.2.2.1 核心能力

| 能力 | 说明 | 输入 |
|------|------|------|
| **多模态食物识别** | 支持图片OCR + 文本描述两种输入方式 | 图片/文本 |
| **营养成分计算** | 查询营养数据库,计算热量、蛋白质、脂肪等 | 食物名称列表 |
| **个性化建议** | 基于用户画像和健康目标,生成饮食建议 | 营养数据 + 用户画像 |
| **用户词典** | 支持用户自定义食物映射,覆盖默认识别 | 用户自定义映射 |

##### 3.2.2.2 LangGraph状态机设计

**State定义**:

```python
class NutritionAgentState(TypedDict):
    # 输入(由编排层传入)
    user_message: str
    attachments: list[dict]          # 图片附件
    user_profile: dict               # 用户画像

    # 中间状态
    input_mode: str                  # "image" | "text"
    ocr_text: str                    # OCR识别的原始文本
    extracted_foods: list[dict]      # LLM提取的食物列表
    nutrition_data: list[dict]       # 从ES查询到的营养数据
    user_dict_hits: list[dict]       # 用户词典命中结果

    # 输出
    result: dict                     # 返回给编排层的结构化结果
```

**状态图流程**:

```
┌─────────────────────────────────────────────────────────┐
│              Nutrition Agent 状态图                       │
└─────────────────────────────────────────────────────────┘

                  ┌──────────────┐
                  │    START     │
                  └──────┬───────┘
                         ↓
              ┌────────────────────┐
              │  detect_input_mode │
              │  判断输入类型       │
              └────────┬───────────┘
                  ┌────┴────┐
                  ↓         ↓
          有图片附件     纯文本输入
                  │         │
                  ↓         │
        ┌──────────────┐    │
        │ image_process│    │
        │ 图像预处理    │    │
        │ (Pillow)     │    │
        └──────┬───────┘    │
               ↓            │
        ┌──────────────┐    │
        │ ocr_extract  │    │
        │ OCR文字识别   │    │
        │(pytesseract) │    │
        └──────┬───────┘    │
               │            │
               └──────┬─────┘
                      ↓
            ┌──────────────────┐
            │ llm_extract_foods│
            │ LLM提取食物列表   │
            │ (名称+份量)       │
            └────────┬─────────┘
                     ↓
            ┌──────────────────┐
            │ check_user_dict  │
            │ 查询用户自定义    │
            │ 食物映射          │
            └────────┬─────────┘
                     ↓
            ┌──────────────────┐
            │ query_nutrition  │
            │ ES查询营养数据    │
            │ (全文搜索+模糊)   │
            └────────┬─────────┘
                     ↓
            ┌──────────────────┐
            │ calculate        │
            │ 按份量计算营养    │
            │ 汇总总热量        │
            └────────┬─────────┘
                     ↓
            ┌──────────────────┐
            │ generate_advice  │
            │ LLM生成饮食建议   │
            │ (结合用户画像)     │
            └────────┬─────────┘
                     ↓
              ┌────────────┐
              │    END     │
              └────────────┘
```

##### 3.2.2.3 各节点详细设计

**1. image_process — 图像预处理**

```python
from PIL import Image, ImageEnhance, ImageFilter

def preprocess_image(image_bytes: bytes) -> Image:
    img = Image.open(io.BytesIO(image_bytes))
    # 自动旋转(根据EXIF)
    img = ImageOps.exif_transpose(img)
    # 灰度化(提升OCR准确率)
    img = img.convert("L")
    # 对比度增强
    img = ImageEnhance.Contrast(img).enhance(1.5)
    # 锐化
    img = img.filter(ImageFilter.SHARPEN)
    # 限制尺寸(长边不超过2000px)
    img.thumbnail((2000, 2000))
    return img
```

**2. ocr_extract — OCR文字识别**

```python
import pytesseract

def ocr_extract(img: Image) -> str:
    # 中英文混合识别
    text = pytesseract.image_to_string(img, lang="chi_sim+eng")
    return text.strip()
```

**3. llm_extract_foods — LLM食物提取**

无论输入来源是OCR文本还是用户直接输入的文本,统一由LLM提取结构化食物列表:

```python
FOOD_EXTRACT_PROMPT = """
从以下文本中提取食物信息,返回JSON数组。

文本: {input_text}

返回格式:
{{
  "foods": [
    {{
      "name": "食物名称(标准化)",
      "raw_name": "原始文本中的名称",
      "quantity": "份量描述(如: 一碗、200g、一个)",
      "quantity_grams": 估算克数(整数),
      "confidence": 0.0-1.0
    }}
  ]
}}

规则:
- 将口语化描述标准化(如"宫保鸡丁"保持不变,"鸡丁"→"宫保鸡丁"需要上下文支持)
- 如果没有明确份量,按常规一人份估算
- confidence < 0.5 的食物标记出来,后续可能需要用户确认
"""
```

**4. check_user_dict — 用户词典查询**

用户可以自定义食物映射,覆盖默认识别结果。例如用户定义"妈妈的红烧肉"→"红烧肉(少油版)"。

```python
async def check_user_dict(state: NutritionAgentState) -> dict:
    user_id = state["user_profile"]["user_id"]
    foods = state["extracted_foods"]
    # 查询PostgreSQL中的用户自定义食物映射表
    for food in foods:
        mapping = await db.query(
            "SELECT mapped_name FROM user_food_dict WHERE user_id=$1 AND alias=$2",
            user_id, food["name"]
        )
        if mapping:
            food["name"] = mapping["mapped_name"]
            food["from_user_dict"] = True
    return {"extracted_foods": foods}
```

**5. query_nutrition — ES营养数据查询**

```python
async def query_nutrition(state: NutritionAgentState) -> dict:
    results = []
    for food in state["extracted_foods"]:
        # ES全文搜索 + 模糊匹配
        es_result = await es.search(
            index="nutrition_db",
            body={
                "query": {
                    "multi_match": {
                        "query": food["name"],
                        "fields": ["name^3", "aliases", "category"],
                        "fuzziness": "AUTO"
                    }
                },
                "size": 1
            }
        )
        if es_result["hits"]["hits"]:
            hit = es_result["hits"]["hits"][0]["_source"]
            results.append({
                "food_name": food["name"],
                "matched_name": hit["name"],
                "quantity_grams": food["quantity_grams"],
                "per_100g": hit["nutrition_per_100g"],  # 每100g营养成分
                "score": es_result["hits"]["hits"][0]["_score"]
            })
    return {"nutrition_data": results}
```

**6. calculate — 营养计算**

按实际份量计算每种食物的营养成分,并汇总:

```python
def calculate_nutrition(nutrition_data: list[dict]) -> dict:
    total = {"calories": 0, "protein": 0, "fat": 0, "carbs": 0, "fiber": 0, "sodium": 0}
    items = []
    for item in nutrition_data:
        ratio = item["quantity_grams"] / 100
        per_100g = item["per_100g"]
        calculated = {k: round(v * ratio, 1) for k, v in per_100g.items()}
        items.append({"food": item["food_name"], "grams": item["quantity_grams"], **calculated})
        for k in total:
            total[k] += calculated.get(k, 0)
    total = {k: round(v, 1) for k, v in total.items()}
    return {"items": items, "total": total}
```

**7. generate_advice — 饮食建议生成**

```python
NUTRITION_ADVICE_PROMPT = """
你是营养分析师。基于以下信息生成简洁的饮食建议。

用户画像:
- 健康目标: {health_goals}
- 过敏原: {allergies}
- 饮食限制: {diet_restrictions}

本次饮食分析:
{nutrition_summary}

请返回:
{{
  "advice": "简洁的饮食建议(2-3句话)",
  "warnings": ["需要注意的问题(如过敏原、超标项)"],
  "score": 1-10的饮食评分
}}
"""
```

##### 3.2.2.4 工具注册

| 工具名 | 功能 | 说明 |
|--------|------|------|
| `ocr_recognize` | 图片OCR识别 | Pillow预处理 + pytesseract |
| `search_nutrition_db` | 营养数据库查询 | ES全文搜索,返回每100g营养成分 |
| `get_user_food_dict` | 查询用户自定义食物映射 | PostgreSQL查询 |

##### 3.2.2.5 输出格式

营养Agent返回给编排层的标准结构:

```json
{
  "agent": "nutrition",
  "status": "success",
  "data": {
    "foods": [
      {
        "name": "宫保鸡丁",
        "grams": 250,
        "calories": 350,
        "protein": 22.5,
        "fat": 18.0,
        "carbs": 25.0
      }
    ],
    "total": {
      "calories": 350,
      "protein": 22.5,
      "fat": 18.0,
      "carbs": 25.0,
      "fiber": 2.1,
      "sodium": 850
    },
    "advice": "这顿饭热量适中,但钠含量偏高(850mg),考虑到您的低钠饮食要求,建议下一餐减少调味料用量。",
    "warnings": ["钠含量偏高,注意低钠饮食目标"],
    "score": 6,
    "ocr_text": "宫保鸡丁 米饭..."
  }
}
```

#### 3.2.3 环境感知Agent (Environment Agent) - 子Agent

**职责定位**: 实时环境数据获取、健康风险评估、预警信息生成

##### 3.2.3.1 核心能力

| 能力 | 说明 | 数据源 |
|------|------|--------|
| **空气质量监测** | 获取AQI、PM2.5、PM10等污染物数据 | OpenAQ API |
| **天气影响评估** | 获取温度、湿度、紫外线等,评估对健康的影响 | OpenWeatherMap API |
| **交通健康关联** | 评估通勤时长对运动时间的影响,拥堵路段空气质量预警 | TomTom API |
| **健康风险评估** | 综合环境数据,结合用户健康状况生成风险等级 | LLM推理 |
| **个性化预警** | 根据用户过敏史、呼吸系统疾病等提供针对性建议 | 用户画像 + 环境数据 |

##### 3.2.3.2 LangGraph状态机设计

**State定义**:

```python
class EnvironmentAgentState(TypedDict):
    # 输入
    user_message: str
    user_profile: dict
    location: dict | None            # {"lat": 39.9, "lon": 116.4, "city": "北京"}

    # 中间状态 — 各API返回的原始数据
    air_quality: dict | None         # OpenAQ返回
    weather: dict | None             # OpenWeatherMap返回
    traffic: dict | None             # TomTom返回
    api_errors: list[str]            # 失败的API记录(用于降级)

    # 输出
    result: dict
```

**状态图流程**:

```
┌─────────────────────────────────────────────────────────┐
│              Environment Agent 状态图                     │
└─────────────────────────────────────────────────────────┘

                  ┌──────────────┐
                  │    START     │
                  └──────┬───────┘
                         ↓
              ┌────────────────────┐
              │  resolve_location  │
              │  解析用户位置       │
              │  (从消息/画像/IP)   │
              └────────┬───────────┘
                       ↓
        ┌──────────────┼──────────────┐
        │              │              │
        ↓              ↓              ↓
 ┌────────────┐ ┌────────────┐ ┌────────────┐
 │fetch_air   │ │fetch_weather│ │fetch_traffic│
 │空气质量API │ │天气API      │ │交通API      │
 │(OpenAQ)   │ │(OWM)       │ │(TomTom)    │
 └─────┬──────┘ └─────┬──────┘ └─────┬──────┘
       │              │              │
       └──────────────┼──────────────┘
                      ↓  (全部完成后)
            ┌──────────────────┐
            │ assess_risk      │
            │ LLM综合风险评估   │
            │ (结合用户画像)     │
            └────────┬─────────┘
                     ↓
            ┌──────────────────┐
            │ generate_advice  │
            │ 生成个性化建议    │
            │ + 预警信息        │
            └────────┬─────────┘
                     ↓
              ┌────────────┐
              │    END     │
              └────────────┘
```

> 注: fetch_air、fetch_weather、fetch_traffic三个节点并行执行,任一失败时记录到api_errors,由assess_risk节点基于可用数据降级评估。

##### 3.2.3.3 各节点详细设计

**1. resolve_location — 位置解析**

位置信息的获取优先级:

| 优先级 | 来源 | 说明 |
|--------|------|------|
| 1 | 用户消息 | 用户明确提到城市名,如"北京空气怎么样" |
| 2 | 前端context | 前端通过Geolocation API传入经纬度 |
| 3 | 用户画像 | 画像中记录的常住城市 |
| 4 | 默认值 | 无法获取时使用IP定位或提示用户提供 |

```python
async def resolve_location(state: EnvironmentAgentState) -> dict:
    # 1. 尝试从用户消息中提取城市
    city = extract_city_from_text(state["user_message"])
    if city:
        return {"location": geocode(city)}
    # 2. 前端传入的经纬度
    if state.get("location"):
        return 
    # 3. 用户画像中的城市
    profile_city = state["user_profile"].get("lifestyle", {}).get("city")
    if profile_city:
        return {"location": geocode(profile_city)}
    # 4. 默认
    return {"location": None, "api_errors": ["无法确定用户位置,环境数据可能不准确"]}
```

**2. fetch_air — 空气质量查询**

```python
async def fetch_air_quality(state: EnvironmentAgentState) -> dict:
    try:
        location = state["location"]
        # OpenAQ API v3
        resp = await httpx_client.get(
            "https://api.openaq.org/v3/locations",
            params={"coordinates": f"{location['lat']},{location['lon']}", "radius": 25000, "limit": 1}
        )
        data = resp.json()
        latest = await httpx_client.get(f"https://api.openaq.org/v3/locations/{data['results'][0]['id']}/latest")
        measurements = latest.json()
        return {"air_quality": {
            "aqi": calculate_aqi(measurements),
            "pm25": get_param(measurements, "pm25"),
            "pm10": get_param(measurements, "pm10"),
            "o3": get_param(measurements, "o3"),
            "no2": get_param(measurements, "no2"),
            "station": data["results"][0]["name"],
            "updated_at": measurements["results"][0]["datetime"]
        }}
    except Exception as e:
        return {"api_errors": [f"空气质量API不可用: {str(e)}"]}
```

**3. fetch_weather — 天气查询**

```python
async def fetch_weather(state: EnvironmentAgentState) -> dict:
    try:
        location = state["location"]
        resp = await httpx_client.get(
            "https://api.openweathermap.org/data/2.5/weather",
            params={"lat": location["lat"], "lon": location["lon"],
                    "appid": OWM_API_KEY, "units": "metric", "lang": "zh_cn"}
        )
        data = resp.json()
        return {"weather": {
            "temp": data["main"]["temp"],
            "feels_like": data["main"]["feels_like"],
            "humidity": data["main"]["humidity"],
            "description": data["weather"][0]["description"],
            "wind_speed": data["wind"]["speed"],
            "uvi": data.get("uvi"),  # 紫外线指数(需One Call API)
        }}
    except Exception as e:
        return {"api_errors": [f"天气API不可用: {str(e)}"]}
```

**4. fetch_traffic — 交通查询**

```python
async def fetch_traffic(state: EnvironmentAgentState) -> dict:
    try:
        location = state["location"]
        resp = await httpx_client.get(
            f"https://api.tomtom.com/traffic/services/4/flowSegmentData/absolute/10/json",
            params={"point": f"{location['lat']},{location['lon']}", "key": TOMTOM_API_KEY}
        )
        data = resp.json()["flowSegmentData"]
        return {"traffic": {
            "current_speed": data["currentSpeed"],
            "free_flow_speed": data["freeFlowSpeed"],
            "congestion_ratio": round(1 - data["currentSpeed"] / data["freeFlowSpeed"], 2),
            "road_name": data.get("frc", "未知路段"),
        }}
    except Exception as e:
        return {"api_errors": [f"交通API不可用: {str(e)}"]}
```

**5. assess_risk — 综合风险评估**

```python
RISK_ASSESS_PROMPT = """
你是环境健康风险评估专家。基于以下环境数据和用户健康状况,评估健康风险。

用户健康状况:
- 慢性病: {chronic_diseases}
- 过敏史: {allergies}
- 呼吸系统: {respiratory_conditions}

环境数据:
- 空气质量: {air_quality}
- 天气: {weather}
- 交通: {traffic}
- 数据缺失: {api_errors}

返回JSON:
{{
  "risk_level": "low | medium | high | severe",
  "risk_factors": ["具体风险因素"],
  "outdoor_suitable": true/false,
  "exercise_recommendation": "户外运动/室内运动/不建议运动",
  "special_warnings": ["针对用户特殊健康状况的预警"]
}}

规则:
- AQI > 150 或 PM2.5 > 75: 不建议户外运动
- 温度 > 35°C 或 < -10°C: 不建议户外运动
- 用户有哮喘/呼吸系统疾病时,AQI > 100 即预警
- 如有数据缺失,基于可用数据评估,并说明局限性
"""
```

##### 3.2.3.4 工具注册

| 工具名 | 功能 | 说明 |
|--------|------|------|
| `fetch_air_quality` | 查询空气质量 | OpenAQ API,返回AQI/PM2.5等 |
| `fetch_weather` | 查询天气数据 | OpenWeatherMap,返回温度/湿度/风速等 |
| `fetch_traffic` | 查询交通状况 | TomTom API,返回拥堵比/路段速度 |
| `geocode_city` | 城市名→经纬度 | 将用户提到的城市转为坐标 |

##### 3.2.3.5 输出格式

```json
{
  "agent": "environment",
  "status": "success",
  "data": {
    "air_quality": {
      "aqi": 85,
      "level": "良",
      "pm25": 35,
      "main_pollutant": "PM2.5"
    },
    "weather": {
      "temp": 28,
      "feels_like": 31,
      "humidity": 65,
      "description": "多云"
    },
    "traffic": {
      "congestion_ratio": 0.35,
      "description": "轻度拥堵"
    },
    "risk_level": "medium",
    "outdoor_suitable": true,
    "exercise_recommendation": "可以户外运动,但建议避开交通主干道",
    "special_warnings": ["AQI接近100,您有过敏史,建议佩戴口罩"],
    "api_errors": []
  }
}
```

#### 3.2.4 运动规划Agent (Exercise Agent) - 子Agent

**职责定位**: 运动推荐、训练计划生成、运动数据分析

##### 3.2.4.1 核心能力

| 能力 | 说明 | 依赖数据 |
|------|------|---------|
| **个性化推荐** | 基于用户体能、兴趣、可用时间推荐运动 | 用户画像 + 健康档案 |
| **计划生成** | 生成周/月训练计划(如8周减脂计划) | 用户画像 + 健康目标 |
| **数据分析** | 分析历史运动数据,发现趋势,提供改进建议 | 健康档案(步数/心率) |
| **环境适配** | 根据天气、空气质量调整运动建议(室内/室外) | 环境Agent结果 |
| **安全约束** | 根据慢性病、伤病等限制运动强度和类型 | 用户画像(健康状况) |

##### 3.2.4.2 LangGraph状态机设计

**State定义**:

```python
class ExerciseAgentState(TypedDict):
    # 输入
    user_message: str
    user_profile: dict
    intent_detail: str               # "recommend" | "plan" | "analyze"

    # 上下文
    health_records: dict | None      # 从PG查询的运动/心率数据
    environment_data: dict | None    # 环境Agent的结果(如有)

    # 中间状态
    user_fitness_level: str          # "beginner" | "intermediate" | "advanced"
    safety_constraints: list[str]    # 安全限制条件
    candidate_exercises: list[dict]  # 候选运动列表

    # 输出
    result: dict
```

**状态图流程**:

```
┌─────────────────────────────────────────────────────────┐
│              Exercise Agent 状态图                        │
└─────────────────────────────────────────────────────────┘

                  ┌──────────────┐
                  │    START     │
                  └──────┬───────┘
                         ↓
              ┌────────────────────┐
              │  load_fitness_ctx  │
              │  加载运动上下文     │
              │  - 健康档案数据     │
              │  - 评估体能水平     │
              │  - 提取安全约束     │
              └────────┬───────────┘
                       ↓
              ┌────────────────────┐
              │  route_by_intent   │
              │  (条件节点)         │
              └────────┬───────────┘
                  ┌────┼────────┐
                  ↓    ↓        ↓
            recommend  plan   analyze
                  │    │        │
                  ↓    ↓        ↓
        ┌────────────┐ │  ┌──────────────┐
        │ recommend  │ │  │ analyze_data │
        │ 运动推荐    │ │  │ 数据分析      │
        └─────┬──────┘ │  └──────┬───────┘
              │        ↓         │
              │ ┌────────────┐   │
              │ │ gen_plan   │   │
              │ │ 生成训练    │   │
              │ │ 计划        │   │
              │ └─────┬──────┘   │
              │       │          │
              └───────┼──────────┘
                      ↓
            ┌──────────────────┐
            │ apply_env_adjust │
            │ 环境适配调整      │
            │ (如有环境数据)     │
            └────────┬─────────┘
                     ↓
            ┌──────────────────┐
            │ generate_output  │
            │ LLM生成最终建议   │
            └────────┬─────────┘
                     ↓
              ┌────────────┐
              │    END     │
              └────────────┘
```

##### 3.2.4.3 各节点详细设计

**1. load_fitness_ctx — 加载运动上下文**

```python
async def load_fitness_ctx(state: ExerciseAgentState) -> dict:
    user_id = state["user_profile"]["user_id"]
    profile = state["user_profile"]

    # 1. 查询最近30天运动数据
    records = await db.query(
        "SELECT date, steps, distance, calories FROM health_steps "
        "WHERE user_id=$1 AND date >= NOW() - INTERVAL '30 days' ORDER BY date",
        user_id
    )
    # 查询心率数据
    hr_records = await db.query(
        "SELECT date, resting_hr, max_hr, avg_hr FROM health_heart_rate "
        "WHERE user_id=$1 AND date >= NOW() - INTERVAL '30 days' ORDER BY date",
        user_id
    )

    # 2. 评估体能水平
    avg_steps = sum(r["steps"] for r in records) / max(len(records), 1)
    exercise_freq = profile.get("lifestyle", {}).get("exercise_frequency", "0次/周")
    fitness_level = assess_fitness_level(avg_steps, exercise_freq)

    # 3. 提取安全约束
    constraints = []
    chronic = profile.get("health_status", ).get("chronic_diseases", [])
    if "高血压" in chronic:
        constraints.append("避免高强度无氧运动和憋气动作,心率不宜超过最大心率的70%")
    if "膝关节损伤" in chronic or "关节炎" in chronic:
        constraints.append("避免高冲击运动(跑步、跳绳),推荐游泳、骑行等低冲击运动")
    if "糖尿病" in chronic:
        constraints.append("运动前后监测血糖,随身携带糖果,避免空腹运动")

    return {
        "health_records": {"steps": records, "heart_rate": hr_records},
        "user_fitness_level": fitness_level,
        "safety_constraints": constraints
    }

def assess_fitness_level(avg_steps: float, exercise_freq: str) -> str:
    freq_num = int(exercise_freq[0]) if exercise_freq[0].isdigit() else 0
    if avg_steps > 10000 and freq_num >= 4:
        return "advanced"
    elif avg_steps > 6000 and freq_num >= 2:
        return "intermediate"
    else:
        return "beginner"
```

**2. recommend — 运动推荐**

```python
RECOMMEND_PROMPT = """
你是运动规划师。基于用户信息推荐适合的运动。

用户信息:
- 体能水平: {fitness_level}
- 运动偏好: {exercise_types}
- 可用时间: {available_time}
- 健康目标: {health_goals}
- 安全约束: {safety_constraints}

请推荐3-5种适合的运动,返回JSON:
{{
  "exercises": [
    {{
      "name": "运动名称",
      "type": "有氧/无氧/柔韧性",
      "duration_min": 建议时长(分钟),
      "intensity": "低/中/高",
      "calories_per_hour": 预估每小时消耗卡路里,
      "benefits": "对用户目标的好处",
      "precautions": "注意事项(基于安全约束)"
    }}
  ]
}}
"""
```

**3. gen_plan — 训练计划生成**

```python
GEN_PLAN_PROMPT = """
你是运动规划师。为用户生成个性化训练计划。

用户信息:
- 体能水平: {fitness_level}
- 健康目标: {health_goals}
- 运动偏好: {exercise_types}
- 每周可运动天数: {available_days}
- 安全约束: {safety_constraints}
- 最近30天运动数据摘要: {recent_summary}

请生成一周训练计划,返回JSON:
{{
  "plan_name": "计划名称(如: 4周入门减脂计划)",
  "goal": "计划目标",
  "weekly_schedule": [
    {{
      "day": "周一",
      "type": "训练/休息",
      "exercise": "运动名称",
      "duration_min": 时长,
      "intensity": "低/中/高",
      "details": "具体内容描述"
    }}
  ],
  "progression": "渐进建议(如何逐周增加强度)",
  "notes": "注意事项"
}}

规则:
- 每周至少安排1-2天休息日
- 不要连续两天安排高强度训练
- 初学者从低强度开始,逐步递增
- 严格遵守安全约束
"""
```

**4. analyze_data — 运动数据分析**

```python
async def analyze_data(state: ExerciseAgentState) -> dict:
    records = state["health_records"]
    steps_data = records["steps"]
    hr_data = records["heart_rate"]

    # 计算统计指标
    analysis = {
        "period": "最近30天",
        "steps": {
            "avg_daily": round(sum(r["steps"] for r in steps_data) / max(len(steps_data), 1)),
            "max_daily": max((r["steps"] for r in steps_data), default=0),
            "total": sum(r["steps"] for r in steps_data),
            "active_days": len([r for r in steps_data if r["steps"] > 6000]),
            "trend": calculate_trend([r["steps"] for r in steps_data]),  # "上升"/"下降"/"平稳"
        },
        "heart_rate": {
            "avg_resting": round(sum(r["resting_hr"] for r in hr_data) / max(len(hr_data), 1)),
            "resting_trend": calculate_trend([r["resting_hr"] for r in hr_data]),
        },
        "total_distance_km": round(sum(r["distance"] for r in steps_data), 1),
        "total_calories": round(sum(r["calories"] for r in steps_data)),
    }
    return {"candidate_exercises": [], "health_records": {**records, "analysis": analysis}}

def calculate_trend(values: list[int | float]) -> str:
    if len(values) < 7:
        return "数据不足"
    first_half = sum(values[:len(values)//2]) / (len(values)//2)
    second_half = sum(values[len(values)//2:]) / (len(values) - len(values)//2)
    ratio = second_half / first_half if first_half > 0 else 1
    if ratio > 1.1:
        return "上升"
    elif ratio < 0.9:
        return "下降"
    return "平稳"
```

**5. apply_env_adjust — 环境适配**

当编排层同时调度了环境Agent时,运动Agent可以获取环境数据进行适配:

```python
def apply_env_adjust(state: ExerciseAgentState) -> dict:
    env = state.get("environment_data")
    if not env:
        return {}  # 无环境数据,不调整

    adjustments = []
    aqi = env.get("air_quality", {}).get("aqi", 0)
    temp = env.get("weather", {}).get("temp", 20)

    if aqi > 150:
        adjustments.append("空气质量差,所有运动建议改为室内进行")
    elif aqi > 100:
        adjustments.append("空气质量一般,建议减少户外运动时长或佩戴口罩")

    if temp > 35:
        adjustments.append("高温天气,建议选择清晨或傍晚运动,注意补水")
    elif temp < -5:
        adjustments.append("低温天气,建议室内运动或做好保暖措施")

    return {"env_adjustments": adjustments}
```

**6. generate_output — 最终建议生成**

```python
OUTPUT_PROMPT = """
你是运动规划师。基于以下分析结果,生成简洁的运动建议。

用户体能水平: {fitness_level}
安全约束: {safety_constraints}
分析/推荐结果: {analysis_or_recommendations}
环境适配调整: {env_adjustments}

请生成自然语言的运动建议,要求:
1. 结合用户体能水平,用词恰当
2. 安全约束必须体现在建议中
3. 如有环境调整,自然融入建议
4. 语气鼓励积极,但不夸张
"""
```

##### 3.2.4.4 工具注册

| 工具名 | 功能 | 说明 |
|--------|------|------|
| `get_health_records` | 查询运动/心率数据 | PostgreSQL,支持时间范围筛选 |
| `get_user_profile` | 获取用户画像 | 体能水平、运动偏好、慢性病等 |
| `get_environment_data` | 获取环境数据 | 从环境Agent结果中读取(编排层注入) |

##### 3.2.4.5 输出格式

**运动推荐场景**:

```json
{
  "agent": "exercise",
  "status": "success",
  "data": {
    "type": "recommend",
    "fitness_level": "intermediate",
    "exercises": [
      {
        "name": "慢跑",
        "type": "有氧",
        "duration_min": 30,
        "intensity": "中",
        "calories_per_hour": 400,
        "benefits": "有助于减脂目标,提升心肺功能",
        "precautions": "心率控制在130以下,注意高血压限制"
      },
      {
        "name": "游泳",
        "type": "有氧",
        "duration_min": 45,
        "intensity": "中",
        "calories_per_hour": 500,
        "benefits": "全身运动,关节友好,适合减脂",
        "precautions": "无特殊限制"
      }
    ],
    "env_adjustments": ["空气质量一般,建议减少户外运动时长或佩戴口罩"],
    "safety_constraints": ["避免高强度无氧运动和憋气动作,心率不宜超过最大心率的70%"]
  }
}
```

**数据分析场景**:

```json
{
  "agent": "exercise",
  "status": "success",
  "data": {
    "type": "analyze",
    "analysis": {
      "period": "最近30天",
      "steps": {
        "avg_daily": 7800,
        "max_daily": 15200,
        "active_days": 18,
        "trend": "上升"
      },
      "heart_rate": {
        "avg_resting": 68,
        "resting_trend": "平稳"
      },
      "total_distance_km": 156.3,
      "total_calories": 12500
    },
    "advice": "您最近30天运动量呈上升趋势,日均7800步,活跃天数18天,表现不错。静息心率68bpm保持平稳,心肺功能良好。建议逐步将日均步数提升到10000步以加速减脂目标。"
  }
}
```

### 3.3 Agent协作机制

#### 3.3.1 AgentOrchestrator编排层设计

编排层是整个多Agent系统的流程控制中心,基于LangGraph实现,负责接收健康顾问Agent的调度请求,并行/串行执行子Agent,聚合结果后返回。

**Orchestrator State定义**:

```python
class OrchestratorState(TypedDict):
    # 输入
    tasks: list[dict]                # 待调度的子Agent任务列表
    user_profile: dict               # 用户画像(透传给子Agent)

    # 执行状态
    pending: list[str]               # 待执行的Agent名称
    running: list[str]               # 执行中的Agent名称
    completed: dict[str, dict]       # 已完成: {agent_name: result}
    failed: dict[str, str]           # 失败: {agent_name: error_msg}

    # 配置
    timeout_seconds: int             # 单个Agent超时时间(默认30s)
    max_retries: int                 # 最大重试次数(默认1)
```

**编排层状态图**:

```
┌─────────────────────────────────────────────────────────┐
│              AgentOrchestrator 状态图                     │
└─────────────────────────────────────────────────────────┘

                  ┌──────────────┐
                  │    START     │
                  └──────┬───────┘
                         ↓
              ┌────────────────────┐
              │  resolve_deps      │
              │  解析任务依赖关系   │
              │  划分并行/串行组    │
              └────────┬───────────┘
                       ↓
              ┌────────────────────┐
              │  dispatch_parallel │◄────────┐
              │  并行调度当前批次   │         │
              │  的子Agent         │         │
              └────────┬───────────┘         │
                       ↓                     │
              ┌────────────────────┐         │
              │  wait_results      │         │
              │  等待结果/超时      │         │
              │  处理失败重试       │         │
              └────────┬───────────┘         │
                       ↓                     │
              ┌────────────────────┐         │
              │  has_next_batch?   │─── 是 ──┘
              │  (条件节点)         │
              └────────┬───────────┘
                       │ 否
                       ↓
              ┌────────────────────┐
              │  aggregate         │
              │  聚合所有结果       │
              │  标记失败项         │
              └────────┬───────────┘
                       ↓
                ┌────────────┐
                │    END     │
                └────────────┘
```

#### 3.3.2 任务依赖与调度策略

编排层根据任务间的依赖关系,自动划分为多个执行批次:

**依赖规则**:

| 场景 | 依赖关系 | 执行方式 |
|------|---------|---------|
| 营养 + 环境 | 无依赖 | 并行执行 |
| 环境 → 运动 | 运动Agent需要环境数据做适配 | 串行:先环境,后运动 |
| 营养 + 环境 + 运动 | 运动依赖环境,营养独立 | 第一批: 营养 ∥ 环境;第二批: 运动 |
| 单个Agent | 无依赖 | 直接执行 |

**调度代码**:

```python
async def resolve_deps(state: OrchestratorState) -> dict:
    tasks = state["tasks"]
    agent_names = [t["agent"] for t in tasks]

    # 依赖关系定义
    DEPS = {
        "exercise": ["environment"],  # 运动Agent可选依赖环境Agent的结果
    }

    # 划分批次
    batches = []
    resolved = set()
    remaining = list(tasks)

    while remaining:
        batch = []
        for task in remaining:
            deps = DEPS.get(task["agent"], [])
            # 依赖项已完成 或 依赖项不在本次任务列表中 → 可执行
            if all(d in resolved or d not in agent_names for d in deps):
                batch.append(task)
        if not batch:
            # 循环依赖兜底: 强制执行剩余任务
            batch = remaining
        batches.append(batch)
        for t in batch:
            resolved.add(t["agent"])
            remaining.remove(t)

    return {"execution_batches": batches}
```

**并行调度与超时控制**:

```python
async def dispatch_parallel(state: OrchestratorState) -> dict:
    batch = state["execution_batches"][state["current_batch_idx"]]
    timeout = state.get("timeout_seconds", 30)

    async def run_agent(task: dict) -> tuple[str, dict]:
        agent_name = task["agent"]
        agent = AGENT_REGISTRY[agent_name]
        # 注入前序Agent结果(如环境数据注入运动Agent)
        if state["completed"]:
            task["payload"]["prior_results"] = state["completed"]
        try:
            result = await asyncio.wait_for(
                agent.ainvoke(task["payload"]),
                timeout=timeout
            )
            return agent_name, {"status": "success", "data": result}
        except asyncio.TimeoutError:
            return agent_name, {"status": "timeout", "error": f"{agent_name} 执行超时({timeout}s)"}
        except Exception as e:
            return agent_name, {"status": "error", "error": str(e)}

    # 并行执行当前批次所有Agent
    results = await asyncio.gather(*[run_agent(t) for t in batch])

    completed = dict(state.get("completed", {}))
    failed = dict(state.get("failed", {}))
    for name, result in results:
        if result["status"] == "success":
            completed[name] = result["data"]
        else:
            failed[name] = result["error"]

    return {"completed": completed, "failed": failed}
```

#### 3.3.3 错误处理与降级

| 场景 | 处理策略 |
|------|---------|
| 子Agent超时(>30s) | 标记为失败,不阻塞其他Agent;健康顾问Agent在回复中说明该部分数据暂不可用 |
| 子Agent异常 | 重试1次;仍失败则标记,降级处理 |
| 外部API不可用 | 子Agent内部降级(见4.3.1降级策略),返回缓存数据或空结果 |
| 依赖Agent失败 | 下游Agent仍然执行,但缺少上游数据(如运动Agent没有环境数据时跳过环境适配) |

**降级回复示例**:

```
用户: "空气质量怎么样?适合跑步吗?"

环境Agent超时 → 运动Agent正常执行(无环境适配)

回复:
"根据您的体能水平,今天适合进行30分钟慢跑,心率建议控制在130以下。

⚠️ 环境数据暂时无法获取,建议您出门前关注当地空气质量指数,
AQI超过150时建议改为室内运动。"
```

#### 3.3.4 Agent通信协议

编排层与子Agent之间通过标准化的消息格式通信,所有消息携带traceId用于链路追踪:

**请求消息(编排层 → 子Agent)**:

```python
@dataclass
class AgentRequest:
    request_id: str              # 唯一请求ID
    trace_id: str                # 链路追踪ID(整个用户请求共享)
    agent: str                   # 目标Agent名称
    payload: dict                # 任务负载(user_message, attachments, user_profile等)
    prior_results: dict | None   # 前序Agent的结果(用于依赖注入)
    timeout: int = 30            # 超时秒数
    priority: str = "normal"     # high | normal | low
```

**响应消息(子Agent → 编排层)**:

```python
@dataclass
class AgentResponse:
    request_id: str              # 对应的请求ID
    agent: str                   # 响应Agent名称
    status: str                  # "success" | "error" | "timeout"
    data: dict | None            # 成功时的结构化结果
    error: str | None            # 失败时的错误信息
    duration_ms: int             # 执行耗时(毫秒)
    metadata: dict               # 额外元数据(如调用了哪些工具)
```

#### 3.3.5 协作流程示例

以"我今天吃了宫保鸡丁,空气质量怎么样?适合运动吗?"为例,展示完整的编排流程:

```
用户查询 → 健康顾问Agent(classify_intent)
    │
    │  intent: multi_domain
    │  sub_intents: [nutrition, environment, exercise]
    │
    ↓
AgentOrchestrator(resolve_deps)
    │
    │  依赖分析: exercise 依赖 environment
    │  批次划分:
    │    Batch 1: [nutrition, environment]  ← 并行
    │    Batch 2: [exercise]               ← 等Batch 1完成
    │
    ↓
Batch 1 并行执行:
    ┌──────────────────┐    ┌──────────────────┐
    │ 营养Agent         │    │ 环境Agent         │
    │ "宫保鸡丁"        │    │ 空气质量+天气     │
    │ → 350大卡,钠偏高  │    │ → AQI 85,28°C   │
    │ 耗时: 2.1s        │    │ 耗时: 1.8s        │
    └──────────────────┘    └──────────────────┘
    │
    ↓
Batch 2 串行执行(注入环境数据):
    ┌──────────────────────────────────┐
    │ 运动Agent                        │
    │ 输入: 用户画像 + 环境数据(AQI 85)│
    │ → 可户外运动,建议慢跑30min       │
    │ 耗时: 1.5s                       │
    └──────────────────────────────────┘
    │
    ↓
AgentOrchestrator(aggregate)
    │  聚合3个Agent结果
    │
    ↓
健康顾问Agent(generate_reply)
    │
    ↓
最终回复:
"您今天吃的宫保鸡丁约350大卡,蛋白质22.5g,不过钠含量偏高(850mg),
考虑到您的低钠饮食目标,下一餐建议清淡些。

当前空气质量良好(AQI 85),气温28°C,适合户外运动。
建议您进行30分钟慢跑,心率控制在130以下。

💡 以上建议仅供参考,不能替代专业医疗诊断。"

总耗时: ~3.6s (Batch1 2.1s + Batch2 1.5s)
```

---

## 4. 关键技术模块

### 4.1 记忆系统 (Memory System)

#### 4.1.1 三级记忆架构

```
┌─────────────────────────────────────────────────────────────┐
│                    三级记忆架构                              │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│  短期记忆 (Short-term Memory)                                │
│  ┌─────────────────────────────────────────────────────────┐│
│  │ 存储位置: Redis                                          ││
│  │ 保留时长: 当前会话(最近10轮对话)                         ││
│  │ 数据类型: 对话上下文、临时状态                           ││
│  │ 检索方式: 键值查询                                       ││
│  │ 示例: "用户刚才说胃不舒服"                               ││
│  └─────────────────────────────────────────────────────────┘│
└─────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────┐
│  中期记忆 (Medium-term Memory)                               │
│  ┌─────────────────────────────────────────────────────────┐│
│  │ 存储位置: PostgreSQL + ES                        ││
│  │ 保留时长: 最近30天                                       ││
│  │ 数据类型: 健康目标、近期症状、重要事件                   ││
│  │ 检索方式: 时间窗口查询 + 向量相似度                      ││
│  │ 示例: "用户最近在减脂,目标是减重5kg"                     ││
│  └─────────────────────────────────────────────────────────┘│
└─────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────┐
│  长期记忆 (Long-term Memory)                                 │
│  ┌─────────────────────────────────────────────────────────┐│
│  │ 存储位置: ES向量数据库                             ││
│  │ 保留时长: 永久(用户不删除)                               ││
│  │ 数据类型: 用户画像、慢性病史、过敏史、长期习惯           ││
│  │ 检索方式: 向量语义检索                                   ││
│  │ 示例: "用户有高血压病史,对花生过敏"                      ││
│  └─────────────────────────────────────────────────────────┘│
└─────────────────────────────────────────────────────────────┘
```

#### 4.1.2 用户画像管理

##### 4.1.2.1 画像数据模型

用户画像存储在PostgreSQL中，作为结构化的用户核心数据，供所有Agent在生成回复时引用。

**数据表: user_profiles**

| 字段 | 类型 | 说明 |
|------|------|------|
| id | UUID | 主键 |
| user_id | UUID | 用户ID(外键,唯一) |
| basic_info | JSONB | 基本信息 |
| health_status | JSONB | 健康状况 |
| lifestyle | JSONB | 生活习惯 |
| health_goals | JSONB | 健康目标 |
| diet_preferences | JSONB | 饮食偏好 |
| version | INTEGER | 画像版本号(每次更新+1) |
| updated_at | TIMESTAMP | 最后更新时间 |
| created_at | TIMESTAMP | 创建时间 |

**各JSONB字段结构定义**:

```json
{
  "basic_info": {
    "age": 28,
    "gender": "male",
    "height_cm": 175,
    "weight_kg": 72,
    "bmi": 23.5
  },
  "health_status": {
    "chronic_diseases": ["高血压"],
    "allergies": ["花生", "海鲜"],
    "medications": [
      { "name": "氨氯地平", "dosage": "5mg/日", "since": "2024-01" }
    ],
    "family_history": ["糖尿病"]
  },
  "lifestyle": {
    "sleep_pattern": "23:00-7:00",
    "exercise_frequency": "3次/周",
    "exercise_types": ["跑步", "游泳"],
    "commute_mode": "地铁",
    "smoking": "never",
    "alcohol": "occasional"
  },
  "health_goals": [
    {
      "type": "weight_loss",
      "target": "减重5kg",
      "deadline": "2025-06-01",
      "priority": "high",
      "status": "in_progress"
    }
  ],
  "diet_preferences": {
    "restrictions": ["低钠"],
    "disliked_foods": ["香菜", "苦瓜"],
    "liked_foods": ["鸡胸肉", "西兰花"],
    "meal_pattern": "三餐规律"
  }
}
```

##### 4.1.2.2 画像提取流程

用户画像通过对话自动提取，不需要用户主动填写表单。

```
用户发送消息
    ↓
Agent生成回复(正常对话流程)
    ↓
异步触发画像提取(不阻塞回复)
    ↓
┌──────────────────────────────────┐
│  画像提取Pipeline (Celery异步)   │
│                                  │
│  1. 对话内容送入LLM提取          │
│     Prompt: 从对话中提取用户      │
│     健康相关的结构化信息          │
│     ↓                            │
│  2. LLM返回结构化JSON            │
│     {                            │
│       "extracted_fields": {      │
│         "health_status": {       │
│           "allergies": ["+芒果"] │
│         }                        │
│       },                         │
│       "confidence": 0.85,        │
│       "source_text": "我对芒果过敏"│
│     }                            │
│     ↓                            │
│  3. 置信度过滤(≥0.7才写入)       │
│     ↓                            │
│  4. 合并策略执行                  │
│     ↓                            │
│  5. 写入PostgreSQL               │
└──────────────────────────────────┘
```

**LLM提取Prompt模板**:

```
你是一个健康信息提取助手。请从以下对话中提取用户的健康相关信息。

当前用户画像:
{current_profile}

本轮对话:
用户: {user_message}
助手: {assistant_message}

请提取新增或变更的信息,以JSON格式返回:
- extracted_fields: 提取到的字段(仅返回有变化的字段)
- confidence: 置信度(0-1)
- source_text: 原文依据

注意:
- 只提取用户明确表达的信息,不要推测
- 如果没有新信息,返回空的extracted_fields
```

##### 4.1.2.3 画像合并策略

不同类型的字段采用不同的合并策略，避免信息丢失或错误覆盖：

| 字段类型 | 合并策略 | 示例 |
|---------|---------|------|
| 标量值(age, weight等) | 新值覆盖旧值 | 体重72→70,直接覆盖 |
| 数组值(allergies, chronic_diseases等) | 追加去重,支持"+"(新增)和"-"(移除) | allergies: ["+芒果"] → 追加芒果 |
| 目标值(health_goals) | 按type匹配更新,不存在则新增 | 更新减脂目标的进度 |
| 用药信息(medications) | 按name匹配更新,不存在则新增 | 更新药物剂量 |

**合并伪代码**:

```python
def merge_profile(current: dict, extracted: dict) -> dict:
    for field, value in extracted.items():
        if field not in current:
            current[field] = value
        elif isinstance(value, list):
            # 数组字段: 处理+/-前缀
            for item in value:
                if isinstance(item, str) and item.startswith("-"):
                    current[field] = [x for x in current[field] if x != item[1:]]
                elif isinstance(item, str) and item.startswith("+"):
                    if item[1:] not in current[field]:
                        current[field].append(item[1:])
                else:
                    if item not in current[field]:
                        current[field].append(item)
        elif isinstance(value, dict):
            current[field] = merge_profile(current[field], value)
        else:
            # 标量字段: 直接覆盖
            current[field] = value
    return current
```

##### 4.1.2.4 画像在Agent中的使用

用户画像在Agent生成回复时作为上下文注入，影响回复的个性化程度：

```
┌─────────────────────────────────────────────────────┐
│  Agent回复生成时的画像注入                            │
│                                                     │
│  System Prompt:                                     │
│  ┌───────────────────────────────────────────────┐  │
│  │ 你是AI健康管家。以下是当前用户的健康画像:      │  │
│  │                                               │  │
│  │ - 28岁男性,BMI 23.5                           │  │
│  │ - 高血压病史,服用氨氯地平                      │  │
│  │ - 花生、海鲜过敏                               │  │
│  │ - 当前目标: 减重5kg                            │  │
│  │ - 饮食限制: 低钠                               │  │
│  │                                               │  │
│  │ 请基于以上信息提供个性化建议。                  │  │
│  │ 注意: 避免推荐含过敏原的食物,                  │  │
│  │ 注意高血压相关的运动强度限制。                  │  │
│  └───────────────────────────────────────────────┘  │
│                                                     │
│  各Agent的画像使用侧重:                              │
│  • 营养Agent → 过敏原、饮食偏好、健康目标            │
│  • 运动Agent → 体能水平、慢性病、运动偏好            │
│  • 环境Agent → 过敏史(花粉等)、呼吸系统疾病         │
│  • 健康顾问Agent → 完整画像,综合判断                 │
└─────────────────────────────────────────────────────┘
```

##### 4.1.2.5 画像缓存策略

为避免每次对话都查询数据库，用户画像采用Redis缓存：

- **缓存Key**: `user_profile:{user_id}`
- **缓存格式**: JSON序列化的完整画像
- **过期时间**: 24小时
- **更新策略**: 画像写入PostgreSQL后同步更新Redis缓存(Write-Through)
- **读取顺序**: Redis → PostgreSQL → 初始化空画像

### 4.2 RAG知识检索系统

#### 4.2.1 知识库构建

**数据来源**:
- WHO健康指南
- 中国居民膳食指南
- 睡眠卫生手册
- 慢性病管理指南
- USDA营养数据库

**处理流程**:
1. 文档加载与解析
2. 文档分段(Chunking)
3. 向量化(BGE-M3嵌入模型)
4. 存储到ES

#### 4.2.2 检索增强生成流程

```
用户问题
    ↓
问题向量化
    ↓
向量检索(Top-5)
    ↓
重排序(Reranking)
    ↓
构建上下文
    ↓
LLM生成答案(带引用)
    ↓
返回结果 + 引用来源
```

### 4.3 工具调用系统

#### 4.3.1 工具注册中心

**核心工具**:
1. **OCR工具**: pytesseract图片文字识别
2. **营养数据库**: Elasticsearch全文搜索
3. **空气质量API**: OpenAQ实时数据
4. **天气API**: OpenWeatherMap
5. **交通API**: TomTom交通拥堵

**工具管理**:
- 统一接口定义
- 动态注册与发现
- 超时与重试机制
- 结果缓存

**降级策略**:
当外部API(OpenAQ、TomTom、OpenWeatherMap)不可用时:
- **缓存兜底**: 优先返回Redis中最近一次成功的缓存数据,并标注数据时间
- **功能降级**: 若缓存也过期,则跳过该工具调用,由LLM基于已有信息生成回复,并告知用户该部分数据暂时不可用
- **熔断机制**: 连续失败超过阈值后自动熔断,避免无效请求拖慢整体响应

#### 4.3.2 LLM工具调用机制

**调用流程**:
1. LLM根据用户查询决定调用哪些工具
2. 提取工具调用参数
3. 执行工具调用
4. 将结果返回LLM
5. LLM生成最终答案

### 4.4 多模态理解能力

#### 4.4.1 图片处理流程

```
用户上传图片
    ↓
图像预处理(Pillow)
  - 自动旋转
  - 灰度化
  - 对比度增强
  - 智能缩放
    ↓
OCR识别(pytesseract)
    ↓
文本提取
    ↓
LLM理解(DeepSeek)
    ↓
结构化输出(JSON)
```

---

## 5. 数据架构设计

### 5.1 数据库选型

| 数据类型 | 存储方案 | 用途 | 特点 |
|---------|---------|------|------|
| **向量+全文数据** | Elasticsearch | 记忆存储、知识库检索、食物搜索、营养成分 | 一体化搜索,支持向量+全文 |
| **关系数据** | PostgreSQL | 用户配置、健康档案、对话历史 | 安全存储,服务端管理 |
| **键值数据** | Redis | 会话状态、缓存 | 高性能、分布式 |
| **文件存储** | MinIO / 阿里云OSS | 图片上传、文档存储 | 自主可控,支持S3协议 |

### 5.2 核心数据模型

#### 5.2.1 健康档案数据模型

**存储位置**: PostgreSQL

**核心数据表**:

**1. 运动数据表 (health_steps)**

| 字段 | 类型 | 说明 |
|------|------|------|
| id | UUID | 主键 |
| user_id | UUID | 用户ID |
| date | DATE | 日期 |
| steps | INTEGER | 步数 |
| distance | FLOAT | 距离(公里) |
| calories | FLOAT | 消耗卡路里 |
| created_at | TIMESTAMP | 创建时间 |

**2. 睡眠数据表 (health_sleep)**

| 字段 | 类型 | 说明 |
|------|------|------|
| id | UUID | 主键 |
| user_id | UUID | 用户ID |
| date | DATE | 日期 |
| duration | FLOAT | 睡眠时长(小时) |
| deep_sleep | FLOAT | 深睡时长(小时) |
| light_sleep | FLOAT | 浅睡时长(小时) |
| rem_sleep | FLOAT | REM睡眠(小时) |
| quality | ENUM | 睡眠质量(excellent/good/fair/poor) |
| created_at | TIMESTAMP | 创建时间 |

**3. 心率数据表 (health_heart_rate)**

| 字段 | 类型 | 说明 |
|------|------|------|
| id | UUID | 主键 |
| user_id | UUID | 用户ID |
| date | DATE | 日期 |
| resting_hr | INTEGER | 静息心率 |
| max_hr | INTEGER | 最大心率 |
| avg_hr | INTEGER | 平均心率 |
| hrv | INTEGER | 心率变异性(可选) |
| created_at | TIMESTAMP | 创建时间 |

**4. 数据导入记录表 (health_import_logs)**

| 字段 | 类型 | 说明 |
|------|------|------|
| id | UUID | 主键 |
| user_id | UUID | 用户ID |
| data_type | ENUM | 数据类型(steps/sleep/heart_rate/all) |
| format | ENUM | 格式(csv/json) |
| file_name | VARCHAR | 文件名 |
| record_count | INTEGER | 导入记录数 |
| success_count | INTEGER | 成功数 |
| failed_count | INTEGER | 失败数 |
| status | ENUM | 状态(pending/processing/completed/failed) |
| errors | JSONB | 错误详情 |
| created_at | TIMESTAMP | 创建时间 |
| completed_at | TIMESTAMP | 完成时间 |

#### 5.2.2 营养数据库模型

**FTS5全文搜索表**:

- 食物ID
- 名称、分类
- 别名(JSON)
- 默认份量
- 营养成分(每100g/100ml)
- 修饰符

#### 5.2.3 记忆向量数据模型

**ES向量索引**:

- ID: userId-timestamp
- 向量: 1024维(BGE-M3)
- 元数据:
  - userId
  - content
  - type(short/medium/long)
  - category
  - timestamp
  - importance

---

## 6. 技术选型

### 6.1 大语言模型(LLM)

| 任务类型 | 推荐模型 | 理由 |
|---------|---------|------|
| **复杂推理**(诊断分析、任务规划) | DeepSeek V3 | 成本低(¥1/百万token),中文能力强,推理能力突出 |
| **简单问答**(知识检索、FAQ) | DeepSeek V3 | 统一模型降低运维复杂度,响应速度满足需求 |
| **多模态理解**(图片分析) | DeepSeek VL2 | 与DeepSeek生态统一,中文多模态理解能力强 |
| **嵌入向量**(检索、记忆) | BGE-M3(BAAI) | 国产开源Embedding模型,支持多语言,维度1024 |

### 6.2 Agent框架

**技术方案**: LangChain + LangGraph

- **LangChain**: Agent基础组件、RAG检索链、工具调用
- **LangGraph**: 多Agent工作流编排、状态管理、图结构Agent协作

### 6.3 向量数据库与搜索引擎

**选择**: Elasticsearch 8.x + dense_vector

**理由**:
- 一体化搜索方案: 同时支持全文检索和向量相似度搜索
- 高性能: 基于Lucene索引，支持近似最近邻(ANN)搜索
- 丰富功能: 支持混合检索(文本+向量)、语义重排序
- Python生态: 官方elasticsearch-py客户端，与FastAPI深度集成
- 开源可控: 自主部署，无云服务依赖

**索引设计**:

```json
{
  "mappings": {
    "properties": {
      "content": { "type": "text" },
      "content_vector": {
        "type": "dense_vector",
        "dims": 1024,
        "index": true,
        "similarity": "cosine"
      },
      "user_id": { "type": "keyword" },
      "memory_type": { "type": "keyword" },
      "timestamp": { "type": "date" }
    }
  }
}
```

### 6.4 前端技术栈 (H5 Web)

| 功能 | 技术 | 用途 |
|------|------|------|
| **框架** | Vue 3 + TypeScript | 现代化Web应用开发 |
| **构建工具** | Vite | 快速构建和热更新 |
| **UI组件库** | Element Plus | 企业级UI组件 |
| **状态管理** | Pinia | Vue官方状态管理 |
| **数据请求** | Axios + VueUse | HTTP请求和组合式函数 |
| **路由** | Vue Router 4 | 单页应用路由 |
| **图表** | ECharts | 健康数据可视化 |
| **文件上传** | vue-dropzone | 拖拽文件上传 |
| **CSS方案** | Tailwind CSS | 原子化CSS样式 |

### 6.5 后端技术栈

| 组件 | 技术 | 用途 |
|------|------|------|
| **Web框架** | FastAPI 0.104+ | 高性能REST API |
| **语言** | Python 3.11+ | 类型提示支持 |
| **ASGI服务器** | Uvicorn | 异步HTTP服务器 |
| **数据库** | PostgreSQL 15+ | 关系数据存储 |
| **数据库ORM** | SQLAlchemy 2.0+ | 数据库对象关系映射 |
| **缓存** | Redis 7+ | 会话缓存、热点数据 |
| **OCR** | Tesseract + pytesseract | 图片文字识别 |
| **图像处理** | Pillow (PIL) | 图像预处理 |
| **文件存储** | MinIO / 阿里云OSS | 图片/文件存储 |
| **CSV处理** | pandas | CSV文件解析和数据处理 |
| **数据校验** | Pydantic | 请求数据校验和序列化 |
| **HTTP客户端** | httpx | 异步HTTP客户端 |
| **任务队列** | Celery + Redis | 异步任务处理（如批量导入）|
| **Agent框架** | LangChain + LangGraph | Agent工作流编排 |

---

## 7. 接口概要设计

### 7.1 用户接口(前端→后端)

> **认证说明**: 以下接口均需携带JWT Token(Authorization: Bearer \<token\>),userId由后端从Token中解析获取,前端无需显式传递userId。

#### 7.1.1 对话接口

**POST /api/v1/chat**

**请求**:
- message: 用户消息
- context: 上下文(位置、时间等)
- attachments: 附件(图片等)

**响应**:
- sessionId: 会话ID
- response: 回复内容(文本+结构化数据)
- citations: 引用来源
- agentTrace: Agent执行轨迹

#### 7.1.2 营养分析接口

**POST /api/v1/nutrition/extract**

**请求**:
- imageBase64/imageUrl: 图片(二选一)
- text: 文本描述(可选)

**响应**:
- foods: 食物列表
- nutrition: 营养成分数据
- totalNutrition: 总营养成分
- advice: 饮食建议
- ocrText: OCR文本(调试用)

#### 7.1.3 图片上传接口

**POST /api/v1/upload/image**

**请求**:
- file: 图片文件(multipart/form-data)
- type: 图片类型(chat, avatar, health_report)

**响应**:
- url: 图片访问URL
- thumbnailUrl: 缩略图URL
- width: 图片宽度
- height: 图片高度
- size: 文件大小

#### 7.1.4 智能推荐问题接口

**GET /api/v1/suggestions**

**请求**:
- context: 当前上下文(可选: chat, health, nutrition)
- count: 推荐问题数量(默认5个)

**响应**:
- suggestions: 推荐问题数组
  - id: 问题ID
  - question: 问题文本
  - category: 问题类别(health, nutrition, exercise, environment)
  - confidence: 推荐置信度
  - icon: 问题图标

#### 7.1.5 健康档案管理接口

**健康档案 - 获取用户健康数据**

**GET /api/v1/health/profile**

**请求**:
- type: 数据类型(可选: steps, sleep, heart_rate, all)
- startDate: 开始日期(YYYY-MM-DD)
- endDate: 结束日期(YYYY-MM-DD)

**响应**:
- userId: 用户ID
- summary: 数据摘要
  - totalSteps: 总步数
  - avgSleep: 平均睡眠时长
  - avgHeartRate: 平均心率
- records: 数据记录数组
  - date: 日期
  - steps: 步数
  - sleepDuration: 睡眠时长(小时)
  - sleepQuality: 睡眠质量
  - heartRate: { resting: 静息心率, max: 最大心率 }

**健康档案 - 批量导入健康数据**

**POST /api/v1/health/import**

**请求**:
- format: 数据格式(csv, json)
- dataType: 数据类型(steps, sleep, heart_rate, all)
- file: 上传的文件内容(base64或multipart)

**CSV格式示例**:
```csv
date,steps,sleep_duration,sleep_quality,resting_heart_rate,max_heart_rate
2024-01-01,8500,7.5,good,65,120
2024-01-02,10200,8.0,excellent,62,115
```

**JSON格式示例**:
```json
{
  "records": [
    {
      "date": "2024-01-01",
      "steps": 8500,
      "sleep": { "duration": 7.5, "quality": "good" },
      "heartRate": { "resting": 65, "max": 120 }
    }
  ]
}
```

**响应**:
- status: 导入状态(success, partial, failed)
- importedCount: 成功导入记录数
- failedCount: 失败记录数
- errors: 错误详情数组
- summary: 导入数据摘要

**健康档案 - 删除健康数据**

**DELETE /api/v1/health/records**

**请求**:
- recordIds: 记录ID数组(可选,不传则删除全部)
- dateRange: { startDate, endDate } (可选)

**响应**:
- deletedCount: 删除记录数
- remainingCount: 剩余记录数

### 7.2 Agent间接口

**Agent消息格式**:
- from: 发送Agent
- to: 接收Agent
- type: 消息类型
- payload: 负载数据
- metadata: 元数据(时间戳、追踪ID、优先级)

---

## 8. 安全性设计

### 8.1 数据安全

#### 8.1.1 数据安全存储
- **PostgreSQL**: 安全的数据库存储
- **Redis**: 高性能键值存储

### 8.2 API安全

#### 8.2.1 身份认证
- **JWT**: JSON Web Token认证

#### 8.2.2 限流防刷
- **通用限流**: 100请求/15分钟
- **LLM限流**: 20请求/小时(按用户)

---

## 9. 非功能性需求

### 9.1 性能要求

| 指标 | 目标值 | 说明 |
|------|--------|------|
| 对话响应时间 | < 3秒(首字) | 流式输出,提升体验 |
| 知识检索延迟 | < 500ms | 向量检索+重排序 |
| 图片OCR时间 | < 2秒 | 包含预处理 |
| Agent并行执行 | 支持独立任务并行 | 减少总耗时 |
| 系统可用性 | 99.5% | 允许每月3.6小时维护 |

### 9.2 安全性要求
- 用户数据安全存储
- API访问鉴权(JWT)
- 操作日志审计

### 9.3 可扩展性
- 支持新Agent快速接入
- Agent插件化扩展
- 知识库动态更新
- 微服务架构,模块独立部署

### 9.4 可维护性
- 完善的监控告警
- 日志集中管理
- 配置热更新
- 版本回滚机制

### 9.5 医疗合规性
- **医疗免责声明**: 所有健康建议均附带免责提示,明确说明AI建议不能替代专业医疗诊断
- **危险症状识别与转诊**: 当用户描述胸痛、呼吸困难、意识模糊等紧急症状时,Agent优先提示用户立即就医,不提供自行处理建议
- **输出内容审核**: 通过Guardrail机制对LLM输出进行过滤,禁止生成具体用药剂量、诊断结论等超出健康管理范畴的内容
- **数据合规**: 遵循《个人信息保护法》,健康数据的收集、存储、使用需获得用户明确授权,支持用户数据导出和删除

---

## 总结

本AI健康管家项目采用**多Agent协作架构**,结合**记忆驱动**和**RAG增强**技术,构建了一个个性化、智能化的健康管理平台。系统通过多模态交互(文本、图片),为用户提供7×24小时的健康咨询服务。

项目核心创新点包括:
1. **多Agent协作**: 主从式架构,专业Agent分工协作
2. **记忆驱动**: 三级记忆架构,支持长期用户建模和个性化服务
3. **三级记忆系统**: 短期/中期/长期记忆,实现长期用户建模
4. **多模态能力**: 图片OCR + 文本理解
5. **RAG增强**: 权威医学知识库,解决LLM幻觉问题
