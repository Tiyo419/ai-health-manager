# Phase2 开发计划

**计划日期**: 2026-04-18  
**目标**: 实现专业Agent、完善RAG与记忆系统、完成前端页面  
**预计周期**: 2周（Week 3-4）

---

## 一、已完成工作（Phase1延续）

### 1.1 Phase1完成总结
- ✅ HealthAdvisorAgent完整实现
- ✅ Agent编排器
- ✅ 对话接口（send/stream）
- ✅ 前端聊天界面
- ✅ 会话历史侧边栏

### 1.2 Phase1遗留任务处理
- ✅ 会话历史侧边栏（已完成提交）
- ⏳ RAG检索增强（ES向量检索）
- ⏳ 记忆系统完善

---

## 二、Phase2 核心任务

### 2.1 Week 3: 专业Agent与RAG增强

#### Day 1-2: 营养分析Agent (NutritionAgent)
**当前状态**: 核心代码已完成 ✅

**剩余工作**:
- [ ] 营养数据库接口实现
- [ ] 与HealthAdvisorAgent集成
- [ ] 测试和优化

**文件位置**:
- `app/agents/nutrition/` - 已完成基础实现

**关键功能**:
- 食物识别与提取
- 营养数据查询
- 营养分析与健康评分
- 个性化建议生成

---

#### Day 3-4: RAG检索增强
**当前状态**: 基础TF-IDF实现

**目标**:
- [ ] ES向量检索集成
- [ ] BGE-M3嵌入模型接入
- [ ] 混合检索实现（向量+全文）
- [ ] 重排序（Reranking）

**文件位置**:
- `app/rag/retriever.py` - 需要增强
- `app/rag/embeddings.py` - 新增

---

#### Day 5: 环境感知Agent (EnvironmentAgent)
**当前状态**: 未开始

**目标**:
- [ ] Agent状态机设计
- [ ] OpenAQ API集成（空气质量）
- [ ] OpenWeatherMap API集成（天气）
- [ ] 健康风险评估逻辑

**文件位置**:
- `app/agents/environment/` - 新增

---

### 2.2 Week 4: 记忆系统与前端页面

#### Day 1-2: 运动规划Agent (ExerciseAgent)
**当前状态**: 未开始

**目标**:
- [ ] Agent状态机设计
- [ ] 用户体能评估逻辑
- [ ] 运动计划生成
- [ ] 安全约束检查

**文件位置**:
- `app/agents/exercise/` - 新增

---

#### Day 3-4: 记忆系统完善
**当前状态**: 框架完成

**目标**:
- [ ] 短期记忆Redis集成
- [ ] 长期记忆ES向量存储
- [ ] 记忆检索与注入逻辑
- [ ] 用户画像自动提取

**文件位置**:
- `app/memory/short_term.py` - 完善
- `app/memory/long_term.py` - 完善
- `app/memory/profile.py` - 完善

---

#### Day 5: 前端页面完善
**当前状态**: 基础框架

**目标**:
- [ ] 健康档案页面（数据展示、图表）
- [ ] 数据导入页面（文件上传、解析）
- [ ] 个人设置页面（用户信息、偏好设置）

**文件位置**:
- `ai-health-manager-frontend/src/views/HealthView.vue` - 完善
- `ai-health-manager-frontend/src/views/ImportView.vue` - 完善
- `ai-health-manager-frontend/src/views/ProfileView.vue` - 完善

---

## 三、技术实现要点

### 3.1 NutritionAgent 架构

```
NutritionAgent
├── state.py          # 状态定义 (NutritionState)
├── agent.py          # 主Agent类
├── nodes/            # 工作流节点
│   ├── __init__.py
│   ├── parse_input.py           # 解析输入
│   ├── extract_food.py          # 提取食物
│   ├── query_nutrition.py         # 查询营养
│   ├── analyze_nutrition.py       # 分析营养
│   ├── generate_recommendations.py # 生成建议
│   └── format_response.py         # 格式化响应
└── tools/            # 工具函数
    └── nutrition_db.py  # 营养数据库接口
```

### 3.2 工作流定义

```python
# LangGraph 工作流
parse_input → extract_food → query_nutrition → analyze_nutrition 
→ generate_recommendations → format_response → END
```

### 3.3 关键数据模型

**NutritionState**:
- user_message: 用户原始输入
- food_description: 食物描述
- extracted_foods: 提取的食物列表
- nutrition_data: 营养数据
- total_nutrition: 总营养成分
- health_score: 健康评分
- recommendations: 建议列表
- response: 格式化响应

---

## 四、测试计划

### 4.1 单元测试

**NutritionAgent测试**:
- 输入解析测试
- 食物提取测试
- 营养查询测试
- 营养分析测试
- 建议生成测试
- 响应格式化测试

### 4.2 集成测试

**API测试**:
- 营养分析接口
- 与HealthAdvisorAgent集成
- 与记忆系统集成

**前端测试**:
- 聊天界面营养分析展示
- 响应式布局测试

### 4.3 性能测试

- 营养查询响应时间
- 并发用户处理
- LLM调用优化

---

## 五、风险与应对

### 5.1 技术风险

| 风险 | 可能性 | 影响 | 应对措施 |
|------|--------|------|----------|
| NutritionAgent集成复杂 | 中 | 中 | 先完成独立测试，再逐步集成 |
| ES向量检索性能问题 | 中 | 高 | 提前准备索引优化方案 |
| LLM调用延迟 | 高 | 中 | 实现缓存机制，优化prompt |
| 记忆系统集成复杂 | 中 | 中 | 分阶段实现，先短期后长期 |

### 5.2 资源风险

| 风险 | 可能性 | 影响 | 应对措施 |
|------|--------|------|----------|
| DeepSeek API限制 | 低 | 高 | 准备备用API方案 |
| ES集群资源不足 | 低 | 中 | 监控资源使用 |
| 开发时间紧张 | 中 | 中 | 优先级管理，必要时调整范围 |

---

## 六、交付物清单

### 6.1 后端交付物

- [ ] `app/agents/nutrition/` - 营养分析Agent完整实现
- [ ] `app/agents/environment/` - 环境感知Agent实现
- [ ] `app/agents/exercise/` - 运动规划Agent实现
- [ ] `app/rag/` - RAG检索增强（ES向量检索）
- [ ] `app/memory/` - 记忆系统完善

### 6.2 前端交付物

- [ ] `HealthView.vue` - 健康档案页面
- [ ] `ImportView.vue` - 数据导入页面
- [ ] `ProfileView.vue` - 个人设置页面

### 6.3 文档交付物

- [ ] Phase2 完成报告
- [ ] API接口文档更新
- [ ] Agent使用文档
- [ ] 测试报告

---

## 七、里程碑

| 里程碑 | 时间 | 交付物 | 验收标准 |
|--------|------|--------|----------|
| **M2.1** | Week 3 Day 2 | NutritionAgent完成 | Agent可独立运行，营养分析准确 |
| **M2.2** | Week 3 Day 4 | RAG增强完成 | ES向量检索可用，混合检索完成 |
| **M2.3** | Week 3 Day 5 | EnvironmentAgent完成 | 空气质量/天气API集成可用 |
| **M2.4** | Week 4 Day 2 | ExerciseAgent完成 | 运动计划生成功能可用 |
| **M2.5** | Week 4 Day 4 | 记忆系统完成 | 短期/长期记忆可用，画像可提取 |
| **M2.6** | Week 4 Day 5 | 前端页面完成 | 健康档案/导入/设置页面可用 |

---

## 八、总结

### Phase2 核心目标

1. **3个专业Agent** - 营养/环境/运动分析
2. **RAG增强** - ES向量检索、混合检索
3. **记忆系统** - 短期/长期记忆完善
4. **前端页面** - 健康档案/导入/设置

### 关键成功因素

- 模块化设计，便于独立开发和测试
- 优先完成NutritionAgent，建立模板
- RAG和记忆系统逐步完善，不阻塞Agent开发
- 前端页面并行开发，充分利用时间

### 下一步行动

1. 完成NutritionAgent测试和优化
2. 开始EnvironmentAgent开发
3. 并行进行RAG检索增强
4. 前端页面框架搭建

---

*文档版本*: v1.0  
*创建日期*: 2026-04-18  
*更新日期*: 2026-04-18  
*创建人*: Claude Code
