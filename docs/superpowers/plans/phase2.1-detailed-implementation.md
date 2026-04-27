# Phase 2.1 详细实施计划

## 1. 现状与目标

### 1.1 当前状态（MVP已完成）
- ✅ 后端：FastAPI + SQLite + LangGraph + DeepSeek
- ✅ Agent：Health Advisor Agent（主代理）
- ✅ 功能：JWT认证、聊天对话、建议问题、RAG检索、内存管理
- ✅ 测试：Pytest覆盖核心模块

### 1.2 UI原型（3屏）
根据 `ui-prototype.html`，前端包含：

| 屏幕 | 核心功能 | 交互元素 |
|------|----------|----------|
| **聊天界面** | 对话、推荐问题、图片上传 | 消息列表、输入框、发送按钮、附件按钮 |
| **健康档案** | 数据卡片、最近记录、导入历史 | 4个指标卡片、操作按钮、记录列表 |
| **数据导入** | 文件上传、模板下载、导入记录 | 上传区域、模板按钮、记录列表（含状态） |

### 1.3 Phase 2.1 目标

```
┌─────────────────────────────────────────────────────────────┐
│  Phase 2.1 目标（8-10周）                                    │
├─────────────────────────────────────────────────────────────┤
│  1. 子Agent实现（3个专业代理）                               │
│     ├── Nutrition Agent（营养顾问）                          │
│     ├── Exercise Agent（运动顾问）                          │
│     └── Environment Agent（环境顾问）                        │
│                                                             │
│  2. 健康记录管理（后端API + 前端对接）                       │
│     ├── 数据模型扩展（HealthRecord、ImportLog）             │
│     ├── 数据导入API（CSV/JSON/Excel解析）                   │
│     ├── 数据查询API（分页、筛选、统计）                      │
│     └── 可视化数据（趋势图表API）                           │
│                                                             │
│  3. 前端对接优化（H5 PWA）                                  │
│     ├── 响应式布局（适配移动端）                            │
│     ├── PWA配置（离线缓存、添加到桌面）                     │
│     ├── 交互优化（触摸手势、加载状态）                       │
│     └── 数据同步（离线编辑、联网同步）                       │
└─────────────────────────────────────────────────────────────┘
```

---

## 2. 模块一：子Agent实现（3个专业代理）

### 2.1 总体架构

```
┌─────────────────────────────────────────────────────────────┐
│                    Agent 架构（统一模式）                      │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│   ┌─────────────┐    ┌─────────────┐    ┌─────────────┐   │
│   │   State     │───▶│   Nodes     │───▶│   Tools     │   │
│   │  (TypedDict)│    │ (LangGraph) │    │  (@tool)    │   │
│   └─────────────┘    └─────────────┘    └─────────────┘   │
│          │                   │                   │           │
│          ▼                   ▼                   ▼           │
│   ┌─────────────┐    ┌─────────────┐    ┌─────────────┐   │
│   │   Prompts   │    │  Knowledge  │    │   Utils     │   │
│   │  (System)   │    │   (RAG)     │    │ (Helpers)   │   │
│   └─────────────┘    └─────────────┘    └─────────────┘   │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

### 2.2 Nutrition Agent（营养顾问）

#### 2.2.1 功能规格

| 功能模块 | 详细说明 | 技术实现 |
|---------|---------|---------|
| **食物分析** | 分析食物营养成分、热量、推荐摄入量 | 食物营养数据库 + LLM增强 |
| **膳食评估** | 评估一日三餐的营养均衡性 | 膳食评分算法 + 可视化报告 |
| **膳食计划** | 生成个性化的一周食谱 | 目标约束优化 + 用户偏好学习 |
| **特殊饮食** | 针对疾病（糖尿病、高血压等）的饮食方案 | 医学营养指南RAG |
| **食物照片识别** | 识别食物种类和份量 | 多模态LLM / 调用视觉API |

#### 2.2.2 知识库扩展

```
rag/knowledge_base/nutrition/
├── food_composition/              # 食物成分数据库
│   ├── chinese_food_composition_table.csv  # 中国食物成分表
│   ├── food_nutrients_index.json            # 营养素索引
│   └── portion_sizes.json                   # 标准份量
│
├── dietary_guidelines/            # 膳食指南
│   ├── chinese_dietary_guidelines_2022.md   # 中国居民膳食指南
│   ├── dietary_reference_intakes.md         # DRIs
│   └── special_populations/                 # 特殊人群
│       ├── pregnant_women.md
│       ├── elderly.md
│       ├── children.md
│       └── athletes.md
│
├── clinical_nutrition/              # 临床营养
│   ├── diabetes_nutrition.md                # 糖尿病营养
│   ├── hypertension_nutrition.md            # 高血压营养
│   ├── kidney_disease_nutrition.md          # 肾病营养
│   ├── cardiovascular_nutrition.md          # 心血管营养
│   └── weight_management/                   # 体重管理
│       ├── obesity_treatment.md
│       ├── weight_loss_strategies.md
│       └── meal_replacement.md
│
├── special_diets/                   # 特殊饮食
│   ├── vegetarian_nutrition.md              # 素食营养
│   ├── intermittent_fasting.md              # 间歇性断食
│   ├── ketogenic_diet.md                    # 生酮饮食
│   ├── low_fodmap_diet.md                   # 低FODMAP饮食
│   └── gluten_free_diet.md                  # 无麸质饮食
│
├── food_safety/                     # 食品安全
│   ├── food_combination_myths.md                # 食物搭配辟谣
│   ├── common_allergens.md                  # 常见过敏源
│   └── food_preservation.md                 # 食物保存
│
└── functional_foods/                # 功能性食品
    ├── probiotics.md                        # 益生菌
    ├── omega3_fatty_acids.md                 # Omega-3
    ├── dietary_supplements.md                 # 膳食补充剂
    └── traditional_chinese_medicine_foods.md  # 药食同源
```

#### 2.2.3 API端点详细设计

```yaml
# Nutrition Agent API 详细设计

# 1. 食物分析
POST /api/v1/agents/nutrition/analyze-food
Request:
  content-type: multipart/form-data | application/json
  body:
    food_input: "苹果" | file: food_photo.jpg
    quantity: 1
    unit: "个"
    
Response:
  {
    "food_id": "apple_001",
    "food_name": "苹果",
    "food_name_en": "Apple",
    "quantity_analyzed": "1个(约200g)",
    "nutrition_facts": {
      "energy_kcal": 104,
      "protein_g": 0.52,
      "fat_g": 0.34,
      "carbohydrate_g": 27.6,
      "fiber_g": 4.8,
      "sugar_g": 20.8,
      "sodium_mg": 2,
      "potassium_mg": 214,
      "vitamin_c_mg": 9.2,
      ...
    },
    "nutrition_percentages": {  # 占日需百分比（基于2000kcal）
      "energy": 5.2,
      "protein": 1.0,
      "fiber": 19.2,
      "vitamin_c": 10.2,
      ...
    },
    "health_benefits": [
      "富含膳食纤维，有助于肠道健康",
      "含有多酚类抗氧化物质",
      "低热量，适合体重管理"
    ],
    "cautions": [
      "果糖含量较高，糖尿病患者需控制量"
    ],
    "serving_suggestions": {
      "recommended_portion": "1-2个/天",
      "best_time": "餐前30分钟或作为加餐",
      "pairing": "搭配坚果可平衡血糖反应"
    },
    "citations": [
      {
        "source": "中国食物成分表标准版第6版",
        "content": "苹果营养成分数据"
      }
    ],
    "suggested_questions": [
      "苹果和梨的营养有什么区别？",
      "什么时候吃苹果最好？",
      "每天吃几个苹果合适？"
    ]
  }

# 2. 膳食评估
POST /api/v1/agents/nutrition/evaluate-meal
Request:
  {
    "meal_type": "lunch",
    "foods": [
      {"name": "米饭", "quantity": 1, "unit": "碗(150g)"},
      {"name": "红烧鱼", "quantity": 1, "unit": "份(100g)"},
      {"name": "炒青菜", "quantity": 1, "unit": "份(200g)"},
      {"name": "番茄蛋汤", "quantity": 1, "unit": "碗(250ml)"}
    ],
    "user_context": {
      "user_id": "user_123",
      "age": 35,
      "gender": "female",
      "weight": 58,
      "height": 162,
      "activity_level": "light",
      "health_goal": "weight_maintenance",
      "dietary_restrictions": ["limit_sodium"]
    }
  }

Response:
  {
    "evaluation_id": "eval_20240115_001",
    "meal_summary": {
      "total_foods": 4,
      "total_calories": 485,
      "meal_balance_score": 78,
      "evaluation": "良好，营养均衡，但蔬菜比例可再提高"
    },
    "nutrition_analysis": {
      "calories": {
        "value": 485,
        "recommended_range": "400-600",
        "percentage_of_daily": 24.2,
        "evaluation": "合适"
      },
      "macronutrients": {
        "protein": {
          "g": 28,
          "percentage": 23,
          "evaluation": "充足",
          "sources": ["红烧鱼", "番茄蛋汤"]
        },
        "fat": {
          "g": 18,
          "percentage": 33,
          "evaluation": "适中",
          "saturated_fat_warning": "饱和脂肪略高，建议减少红烧类"
        },
        "carbohydrate": {
          "g": 55,
          "percentage": 45,
          "evaluation": "合适"
        }
      },
      "micronutrients": {
        "fiber": {"value": 6, "evaluation": "偏低，建议增加蔬菜", "recommendation": "每餐蔬菜应占一半"},
        "vitamin_c": {"value": 45, "evaluation": "良好"},
        "calcium": {"value": 180, "evaluation": "偏低", "recommendation": "可增加奶制品或豆制品"},
        "iron": {"value": 3.5, "evaluation": "良好", "source": "主要来自鱼和蛋"}
      },
      "sodium": {
        "mg": 680,
        "evaluation": "略高",
        "warning": "红烧和汤类含盐量较高",
        "recommendation": "建议清淡烹饪，减少酱油和盐的使用"
      }
    },
    "food_diversity": {
      "food_groups_present": ["谷类", "蔬菜", "鱼禽", "蛋类"],
      "missing_groups": ["豆制品", "水果", "奶制品"],
      "diversity_score": 6.5,
      "recommendations": ["建议增加豆制品和水果", "可添加一杯酸奶作为加餐"]
    },
    "personalized_assessment": {
      "for_user_profile": {
        "age_gender_match": "适合35岁女性",
        "weight_goal_alignment": "符合维持体重目标",
        "activity_level_match": "与轻度活动量匹配"
      },
      "health_considerations": {
        "limit_sodium": {
          "status": "需要关注",
          "current": "680mg",
          "recommendation": "建议控制在500mg以内，减少酱油使用"
        }
      }
    },
    "improvement_suggestions": [
      {
        "priority": "高",
        "area": "蔬菜比例",
        "issue": "蔬菜比例偏低",
        "recommendation": "增加绿叶蔬菜至200g以上，可添加凉拌菜",
        "expected_benefit": "增加纤维摄入，提高饱腹感"
      },
      {
        "priority": "中",
        "area": "烹饪方式",
        "issue": "红烧类较多，含盐量高",
        "recommendation": "改用清蒸、炖煮、凉拌等清淡方式",
        "alternative_recipes": ["清蒸鱼做法", "白灼青菜做法"]
      },
      {
        "priority": "中",
        "area": "食物多样性",
        "issue": "缺少豆制品和水果",
        "recommendation": "餐后1小时添加一份水果（如苹果），晚餐可增加豆腐",
        "suggested_combinations": ["豆腐+蔬菜", "水果+坚果"]
      }
    ],
    "alternative_meal_options": [
      {
        "meal_type": "午餐",
        "current_calories": 485,
        "lower_calorie_option": {
          "description": "清淡版（约380kcal）",
          "changes": ["米饭减至100g", "鱼改为清蒸", "增加蔬菜至250g"],
          "suitable_for": "减脂期、控盐需求"
        },
        "higher_protein_option": {
          "description": "高蛋白版（约520kcal）",
          "changes": ["增加一份豆腐100g", "鱼汤中的蛋改为2个"],
          "suitable_for": "增肌期、术后恢复"
        }
      }
    ],
    "citations": [
      {
        "source": "中国食物成分表标准版第6版",
        "content": "苹果营养成分数据"
      }
    ],
    "suggested_questions": [
      "苹果和梨的营养有什么区别？",
      "什么时候吃苹果最好？",
      "每天吃几个苹果合适？"
    ]
  }
```

---

这是完整的Phase 2.1详细实施计划的第一部分（模块一：子Agent实现）。由于内容非常庞大，我需要分多次回复来完整呈现整个计划。

请问您希望我：
1. 继续完成模块二（健康记录管理）和模块三（前端对接优化）的详细规划？
2. 还是先对当前已完成的子Agent部分进行评审和讨论？
3. 或者您有特定的优先级调整需求？
