# API 文档

**版本**: v1.0  
**日期**: 2026-04-19  
**状态**: ✅ 已完成

---

## 目录

1. [概述](#概述)
2. [认证](#认证)
3. [Agent API](#agent-api)
4. [Chat API](#chat-api)
5. [错误码](#错误码)

---

## 概述

### 基础信息

- **Base URL**: `http://localhost:8000/api/v1`
- **Content-Type**: `application/json` 或 `application/x-www-form-urlencoded`
- **Response Format**: JSON

### 健康检查

```http
GET /v1/health
```

**响应示例**:

```json
{
  "status": "healthy",
  "version": "1.0.0"
}
```

### 列出所有 Agent

```http
GET /v1/agents
```

**响应示例**:

```json
{
  "agents": [
    {
      "name": "nutrition",
      "description": "Analyzes food nutrition and provides dietary recommendations",
      "version": "1.0.0"
    },
    {
      "name": "environment",
      "description": "Analyzes environmental conditions and provides health recommendations",
      "version": "1.0.0"
    },
    {
      "name": "exercise",
      "description": "Creates personalized workout plans and fitness recommendations",
      "version": "1.0.0"
    }
  ]
}
```

---

## Agent API

### 1. 营养分析 (Nutrition Agent)

```http
POST /v1/agents/nutrition/analyze
```

**请求参数** (Form Data):

| 字段 | 类型 | 必填 | 描述 |
|------|------|------|------|
| description | string | ✅ | 食物描述或膳食描述 |
| user_id | string | ❌ | 用户ID，用于个性化推荐 |

**请求示例**:

```bash
curl -X POST "http://localhost:8000/api/v1/agents/nutrition/analyze" \
  -d "description=早餐吃了一碗燕麦粥、一个鸡蛋和一杯牛奶" \
  -d "user_id=user_123"
```

**响应示例**:

```json
{
  "success": true,
  "foods": [
    {
      "name": "燕麦粥",
      "amount": 1,
      "unit": "碗",
      "calories": 150
    }
  ],
  "total_nutrition": {
    "calories": 350,
    "protein": 18.5,
    "fat": 12.3,
    "carbs": 45.2
  },
  "health_score": 78.5,
  "recommendations": [
    "早餐营养均衡，建议增加蔬菜摄入",
    "蛋白质摄入充足，有利于肌肉维护"
  ],
  "response": "## 营养分析报告..."
}
```

---

### 2. 环境查询 (Environment Agent)

```http
POST /v1/agents/environment/query
```

**请求参数** (Form Data):

| 字段 | 类型 | 必填 | 描述 |
|------|------|------|------|
| location | string | ✅ | 城市名称或位置查询 (如 "北京市") |
| query_type | string | ❌ | 查询类型: 'air', 'weather', 'all' (默认: all) |

**请求示例**:

```bash
curl -X POST "http://localhost:8000/api/v1/agents/environment/query" \
  -d "location=北京市" \
  -d "query_type=all"
```

**响应示例**:

```json
{
  "success": true,
  "location": {
    "city": "北京市",
    "country": "中国",
    "lat": 39.9042,
    "lon": 116.4074
  },
  "air_quality": {
    "aqi": 85,
    "pm25": 45.5,
    "pm10": 78.2,
    "level": "moderate",
    "primary_pollutant": "PM2.5"
  },
  "weather": {
    "temperature": 22.5,
    "feels_like": 21.8,
    "humidity": 65,
    "weather_description": "多云",
    "wind_speed": 3.5,
    "uv_index": 5
  },
  "health_risk": {
    "overall_risk": "moderate",
    "air_quality_risk": "moderate",
    "weather_risk": "low",
    "uv_risk": "moderate"
  },
  "recommendations": [
    {
      "category": "outdoor_activity",
      "priority": "medium",
      "title": "适度户外活动",
      "description": "当前环境条件一般，可以进行轻度户外活动。"
    }
  ],
  "response": "## 环境健康报告..."
}
```

---

### 3. 运动计划 (Exercise Agent)

```http
POST /v1/agents/exercise/plan
```

**请求参数** (Form Data):

| 字段 | 类型 | 必填 | 描述 |
|------|------|------|------|
| goal | string | ✅ | 健身目标 (如 '减脂', '增肌', '健康') |
| fitness_level | string | ❌ | 体能水平: 'beginner', 'intermediate', 'advanced' (默认: beginner) |
| time_minutes | int | ❌ | 可用时间(分钟) (默认: 30) |
| user_id | string | ❌ | 用户ID，用于个性化计划 |

**请求示例**:

```bash
curl -X POST "http://localhost:8000/api/v1/agents/exercise/plan" \
  -d "goal=减脂" \
  -d "fitness_level=beginner" \
  -d "time_minutes=30"
```

**响应示例**:

```json
{
  "success": true,
  "workout_plan": {
    "plan_type": "cardio",
    "fitness_level": "beginner",
    "goals": ["减脂"],
    "total_duration": 30,
    "exercise_count": 3,
    "warmup_duration": 5,
    "main_duration": 20,
    "cooldown_duration": 5
  },
  "exercises": [
    {
      "name": "快走",
      "duration": 20,
      "intensity": "低",
      "description": "保持舒适速度的快步行走",
      "type": "cardio"
    },
    {
      "name": "开合跳",
      "duration": 5,
      "intensity": "中",
      "description": "每组30秒，间歇休息",
      "sets": 3,
      "type": "cardio"
    }
  ],
  "safety_notes": [
    "初学者应循序渐进，从低强度开始",
    "运动前充分热身5-10分钟",
    "运动后拉伸放松"
  ],
  "fitness_level": "beginner",
  "fitness_goals": ["减脂"],
  "response": "## 个性化运动计划..."
}
```

---

## Chat API

### 统一对话接口

```http
POST /v1/chat/send
```

**请求参数** (Form Data):

| 字段 | 类型 | 必填 | 描述 |
|------|------|------|------|
| message | string | ✅ | 用户消息 |
| session_id | string | ❌ | 会话ID，首次对话可为空 |

**请求示例**:

```bash
curl -X POST "http://localhost:8000/api/v1/chat/send" \
  -d "message=我想减脂，帮我制定一个运动计划" \
  -d "session_id=abc123"
```

**响应示例**:

```json
{
  "reply": "【Exercise】\n## 个性化运动计划...",
  "citations": [],
  "suggested_questions": [
    "这个计划适合每天做吗？",
    "我需要准备什么器材？"
  ],
  "safety_flag": null,
  "intent": "exercise"
}
```

---

## 错误码

| 状态码 | 错误码 | 描述 | 解决方案 |
|--------|--------|------|----------|
| 200 | - | 请求成功 | - |
| 400 | BAD_REQUEST | 请求参数错误 | 检查请求参数格式 |
| 401 | UNAUTHORIZED | 未授权 | 提供有效的认证信息 |
| 403 | FORBIDDEN | 禁止访问 | 检查权限设置 |
| 404 | NOT_FOUND | 资源不存在 | 检查URL路径 |
| 500 | INTERNAL_ERROR | 服务器内部错误 | 联系管理员 |
| 502 | BAD_GATEWAY | 网关错误 | 检查后端服务 |
| 503 | SERVICE_UNAVAILABLE | 服务不可用 | 稍后重试 |
| 504 | GATEWAY_TIMEOUT | 网关超时 | 检查网络连接 |

---

## 附录

### A. 完整 API 端点列表

| 方法 | 端点 | 描述 | 状态 |
|------|------|------|------|
| GET | /v1/health | 健康检查 | ✅ |
| GET | /v1/agents | 列出所有 Agent | ✅ |
| POST | /v1/agents/nutrition/analyze | 营养分析 | ✅ |
| POST | /v1/agents/environment/query | 环境查询 | ✅ |
| POST | /v1/agents/exercise/plan | 运动计划 | ✅ |
| POST | /v1/chat/send | 统一对话接口 | ✅ |
| POST | /v1/chat/stream | 流式对话 | ✅ |
| GET | /v1/chat/history | 获取对话历史 | ✅ |
| POST | /v1/chat/session | 创建新会话 | ✅ |
| GET | /v1/chat/suggestions | 获取建议问题 | ✅ |

### B. 速率限制

| 端点类型 | 限制 | 说明 |
|----------|------|------|
| 普通API | 100/分钟 | 一般API调用 |
| 流式API | 10/分钟 | 流式响应 |
| Agent API | 30/分钟 | Agent调用 |

### C. 联系方式

- **技术支持**: support@aihealth.com
- **API 文档**: https://docs.aihealth.com/api
- **开发者社区**: https://community.aihealth.com

---

**文档版本**: v1.0  
**最后更新**: 2026-04-19
