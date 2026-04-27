# Phase 2 执行计划: 专业Agent与RAG知识检索

## 概述
- **阶段目标**: 实现营养分析Agent、环境感知Agent、运动规划Agent，构建RAG知识检索系统
- **时间预估**: 2周 (10个工作日)
- **依赖条件**: Phase 1已完成 (Agent编排器、健康顾问Agent、对话接口)

---

## Week 3: 营养分析Agent与工具实现

### Day 1-2: 营养分析Agent (NutritionAgent)

#### 任务3.1: 实现营养分析Agent核心类
**文件**: `app/agents/nutrition_agent.py`, `app/agents/graphs/nutrition_graph.py`

**功能要求**:
1. 基于LangGraph实现营养分析状态机
2. 支持图片OCR和文本两种输入方式
3. 食物识别与标准化
4. 营养成分数据库查询
5. 个性化饮食建议生成

**状态定义**:
```python
class NutritionAgentState(TypedDict):
    # 输入
    user_message: str
    attachments: list[dict]
    user_profile: dict
    
    # 中间状态
    input_mode: str  # "image" | "text"
    ocr_text: str
    extracted_foods: list[dict]
    nutrition_data: list[dict]
    user_dict_hits: list[dict]
    
    # 输出
    result: dict
```

**状态图节点**:
1. `detect_input_mode` - 判断输入类型(图片/文本)
2. `image_preprocess` - 图像预处理
3. `ocr_extract` - OCR文字识别
4. `llm_extract_foods` - LLM提取食物列表
5. `check_user_dict` - 查询用户自定义食物映射
6. `query_nutrition` - ES营养数据查询
7. `calculate` - 营养计算
8. `generate_advice` - 饮食建议生成

**验证标准**:
- [ ] 能正确处理图片和文本两种输入
- [ ] OCR识别准确率>80%
- [ ] 食物识别准确
- [ ] 营养成分计算正确
- [ ] 生成的建议个性化

---

#### 任务3.2: OCR工具实现
**文件**: `app/tools/ocr_tool.py`

**功能要求**:
1. 图像预处理 (自动旋转、灰度化、对比度增强、锐化)
2. OCR文字识别 (Tesseract)
3. 文本清洗与格式化

**接口定义**:
```python
class OCRTool:
    async def recognize(self, image_bytes: bytes) -> OCRResult:
        """
        识别图片中的文字
        
        Args:
            image_bytes: 图片二进制数据
            
        Returns:
            OCRResult: 识别结果
                - text: 识别的文本
                - confidence: 置信度
                - blocks: 文本块列表(含位置信息)
        """
        pass
    
    def preprocess_image(self, image: Image.Image) -> Image.Image:
        """图像预处理"""
        pass
```

**验证标准**:
- [ ] 支持PNG、JPG格式
- [ ] 自动处理图片旋转(EXIF)
- [ ] 中文识别准确率>80%
- [ ] 处理时间<2秒

---

### Day 3-4: 营养数据库工具与ES索引

#### 任务3.3: 营养数据库工具实现
**文件**: `app/tools/nutrition_db_tool.py`

**功能要求**:
1. ES营养数据查询
2. 模糊匹配与搜索
3. 营养成分计算

**接口定义**:
```python
class NutritionDBTool:
    async def search_food(self, query: str, limit: int = 5) -> list[FoodItem]:
        """
        搜索食物
        
        Args:
            query: 搜索关键词
            limit: 返回结果数量
            
        Returns:
            FoodItem列表，每项包含:
                - name: 食物名称
                - aliases: 别名列表
                - category: 分类
                - nutrition_per_100g: 每100g营养成分
                - default_weight: 默认份量(g)
        """
        pass
    
    async def get_food_by_name(self, name: str) -> FoodItem | None:
        """精确匹配食物名称"""
        pass
    
    def calculate_nutrition(self, food: FoodItem, weight_grams: float) -> NutritionData:
        """计算指定重量的营养成分"""
        pass
```

**ES索引设计**:
```json
{
  "mappings": {
    "properties": {
      "name": { "type": "text", "analyzer": "ik_max_word" },
      "aliases": { "type": "keyword" },
      "category": { "type": "keyword" },
      "nutrition_per_100g": {
        "properties": {
          "calories": { "type": "float" },
          "protein": { "type": "float" },
          "fat": { "type": "float" },
          "carbs": { "type": "float" },
          "fiber": { "type": "float" },
          "sodium": { "type": "float" }
        }
      },
      "default_weight": { "type": "integer" },
      "name_vector": {
        "type": "dense_vector",
        "dims": 1024
      }
    }
  }
}
```

**验证标准**:
- [ ] ES索引创建成功
- [ ] 能根据食物名称搜索
- [ ] 模糊匹配准确
- [ ] 营养成分计算正确

---

#### 任务3.4: 营养数据导入脚本
**文件**: `scripts/import_nutrition_data.py`

**功能要求**:
1. 读取USDA营养数据库或其他开源数据源
2. 数据清洗与格式化
3. 向量化处理 (BGE-M3)
4. 批量导入ES

**验证标准**:
- [ ] 导入数据量>1000种食物
- [ ] 数据格式符合ES索引定义
- [ ] 向量嵌入正确生成

---

### Day 5: 营养分析Agent集成测试

#### 任务3.5: 集成测试
**文件**: `tests/test_nutrition_agent.py`

**测试场景**:
1. 图片输入 → OCR识别 → 食物提取 → 营养分析
2. 文本输入 → 食物提取 → 营养分析
3. 用户自定义食物词典命中
4. 多个食物同时分析

**验证标准**:
- [ ] 所有测试用例通过
- [ ] 代码覆盖率>80%

---

## Week 4: RAG系统与更多专业Agent

### Day 1-2: RAG知识检索系统

#### 任务4.1: RAG检索器实现
**文件**: `app/rag/retriever.py`, `app/rag/reranker.py`

**功能要求**:
1. 查询向量化 (BGE-M3)
2. 混合检索 (向量 + 全文)
3. 重排序 (Reranking)
4. 检索结果缓存

**接口定义**:
```python
class RAGRetriever:
    def __init__(self, es_client, embedding_model):
        self.es = es_client
        self.embedding = embedding_model
    
    async def retrieve(
        self,
        query: str,
        user_id: str | None = None,
        top_k: int = 5,
        use_vector: bool = True,
        use_keyword: bool = True
    ) -> list[RetrievalResult]:
        """
        检索相关知识
        
        Args:
            query: 查询文本
            user_id: 用户ID (用于过滤用户相关记忆)
            top_k: 返回结果数量
            use_vector: 是否使用向量检索
            use_keyword: 是否使用关键词检索
            
        Returns:
            RetrievalResult列表，每项包含:
                - content: 文本内容
                - source: 来源
                - score: 相关度分数
                - metadata: 元数据
        """
        pass
    
    async def _vector_search(self, query_vector: list[float], top_k: int) -> list[dict]:
        """向量检索"""
        pass
    
    async def _keyword_search(self, query: str, top_k: int) -> list[dict]:
        """关键词检索"""
        pass
    
    def _rerank(self, results: list[dict], query: str) -> list[dict]:
        """重排序"""
        pass
```

**验证标准**:
- [ ] 向量检索正确执行
- [ ] 全文检索正确执行
- [ ] 混合检索结果合并正确
- [ ] 重排序提升相关性

---

#### 任务4.2: 医学知识库构建
**文件**: `app/rag/knowledge_base.py`, `scripts/init_knowledge_base.py`

**功能要求**:
1. 医学文档数据导入脚本
2. 文档分段(Chunking)策略
3. 向量化处理 (BGE-M3)
4. ES索引创建与数据导入

**知识库内容**:
- WHO健康指南
- 中国居民膳食指南
- 睡眠卫生手册
- 慢性病管理指南
- 常见疾病科普知识

**ES索引设计**:
```json
{
  "mappings": {
    "properties": {
      "content": { "type": "text", "analyzer": "ik_max_word" },
      "content_vector": {
        "type": "dense_vector",
        "dims": 1024,
        "index": true,
        "similarity": "cosine"
      },
      "source": { "type": "keyword" },
      "category": { "type": "keyword" },
      "chunk_index": { "type": "integer" },
      "timestamp": { "type": "date" }
    }
  }
}
```

**验证标准**:
- [ ] 知识库初始化脚本运行成功
- [ ] 文档正确分段
- [ ] 向量嵌入正确生成
- [ ] ES索引数据可检索

---

### Day 3-4: 环境感知Agent与运动规划Agent

#### 任务4.3: 环境感知Agent (EnvironmentAgent)
**文件**: `app/agents/environment_agent.py`, `app/agents/graphs/environment_graph.py`

**功能描述**:
1. 实时空气质量数据获取 (OpenAQ)
2. 天气数据获取与健康影响评估 (OpenWeatherMap)
3. 交通状况分析 (TomTom)
4. 健康风险预警生成

**状态定义**:
```python
class EnvironmentAgentState(TypedDict):
    user_message: str
    user_profile: dict
    location: dict | None
    
    air_quality: dict | None
    weather: dict | None
    traffic: dict | None
    api_errors: list[str]
    
    result: dict
```

**状态图节点**:
1. `resolve_location` - 解析用户位置
2. `fetch_air_quality` - 获取空气质量
3. `fetch_weather` - 获取天气数据
4. `fetch_traffic` - 获取交通状况
5. `assess_risk` - 健康风险评估
6. `generate_advice` - 生成建议

**外部API工具**:
```python
class AirQualityTool:
    async def fetch(self, lat: float, lon: float) -> AirQualityData:
        """从OpenAQ获取空气质量数据"""
        pass

class WeatherTool:
    async def fetch(self, lat: float, lon: float) -> WeatherData:
        """从OpenWeatherMap获取天气数据"""
        pass

class TrafficTool:
    async def fetch(self, lat: float, lon: float) -> TrafficData:
        """从TomTom获取交通数据"""
        pass
```

**验证标准**:
- [ ] 能正确获取空气质量数据
- [ ] 能正确获取天气数据
- [ ] 能正确获取交通数据
- [ ] 健康风险评估准确
- [ ] API失败时有降级处理

---

#### 任务4.4: 运动规划Agent (ExerciseAgent)
**文件**: `app/agents/exercise_agent.py`, `app/agents/graphs/exercise_graph.py`

**功能描述**:
1. 个性化运动推荐
2. 训练计划生成
3. 运动数据分析
4. 安全约束检查

**状态定义**:
```python
class ExerciseAgentState(TypedDict):
    user_message: str
    user_profile: dict
    intent_detail: str  # "recommend" | "plan" | "analyze"
    
    health_records: dict | None
    environment_data: dict | None
    
    user_fitness_level: str
    safety_constraints: list[str]
    candidate_exercises: list[dict]
    
    result: dict
```

**状态图节点**:
1. `load_fitness_ctx` - 加载运动上下文
2. `route_by_intent` - 按意图路由
3. `recommend` - 运动推荐
4. `gen_plan` - 生成训练计划
5. `analyze_data` - 数据分析
6. `apply_env_adjust` - 环境适配调整
7. `generate_output` - 生成输出

**验证标准**:
- [ ] 能正确评估用户体能水平
- [ ] 运动推荐符合用户偏好
- [ ] 训练计划安全可行
- [ ] 数据分析准确

---

### Day 5: 集成测试与文档

#### 任务4.5: RAG与Agent集成测试
**文件**: `tests/test_rag.py`, `tests/test_environment_agent.py`, `tests/test_exercise_agent.py`

**测试场景**:
1. RAG检索准确性测试
2. 环境Agent外部API测试 (Mock)
3. 运动Agent数据分析测试
4. 多Agent协作测试

**验证标准**:
- [ ] 所有测试用例通过
- [ ] 代码覆盖率>80%

---

## 交付物清单

### 代码文件
1. `app/agents/nutrition_agent.py` - 营养分析Agent
2. `app/agents/environment_agent.py` - 环境感知Agent
3. `app/agents/exercise_agent.py` - 运动规划Agent
4. `app/agents/graphs/nutrition_graph.py` - 营养Agent状态机
5. `app/agents/graphs/environment_graph.py` - 环境Agent状态机
6. `app/agents/graphs/exercise_graph.py` - 运动Agent状态机
7. `app/rag/retriever.py` - RAG检索器
8. `app/rag/reranker.py` - 重排序器
9. `app/rag/knowledge_base.py` - 知识库管理
10. `app/tools/ocr_tool.py` - OCR工具
11. `app/tools/nutrition_db_tool.py` - 营养数据库工具
12. `app/tools/external_apis.py` - 外部API工具

### 脚本文件
1. `scripts/init_knowledge_base.py` - 知识库初始化脚本
2. `scripts/import_nutrition_data.py` - 营养数据导入脚本

### 测试文件
1. `tests/test_nutrition_agent.py` - 营养Agent测试
2. `tests/test_environment_agent.py` - 环境Agent测试
3. `tests/test_exercise_agent.py` - 运动Agent测试
4. `tests/test_rag.py` - RAG检索测试
5. `tests/test_ocr_tool.py` - OCR工具测试

---

## 风险与应对

| 风险 | 可能性 | 影响 | 应对措施 |
|------|--------|------|----------|
| 外部API限制 | 高 | 中 | 实现缓存机制，准备Mock数据 |
| OCR准确率不足 | 中 | 中 | 增加图像预处理，备选多OCR引擎 |
| ES向量检索性能 | 中 | 高 | 监控性能，必要时优化索引 |
| 知识库数据质量 | 中 | 中 | 数据来源筛选，人工校验 |

---

## 下一步

Phase 2完成后，将进入Phase 3: API完善与前端基础

---

*本文档由 AI 助手根据技术方案文档生成，用于指导 Phase 2 开发工作。*
