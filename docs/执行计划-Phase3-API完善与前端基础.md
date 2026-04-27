# Phase 3 执行计划: API完善与前端基础

## 概述
- **阶段目标**: 完善API接口，实现中长期记忆，搭建前端基础框架
- **时间预估**: 2周 (10个工作日)
- **依赖条件**: Phase 1-2已完成 (核心Agent、专业Agent、RAG)

---

## Week 5: 记忆系统完善与API实现

### Day 1-2: 中长期记忆实现

#### 任务5.1: 中长期记忆系统
**文件**: `app/memory/long_term_memory.py`

**功能要求**:
1. 记忆向量存储 (ES)
2. 记忆语义检索
3. 记忆写入与更新
4. 记忆重要性评估
5. 记忆压缩与总结

**接口定义**:
```python
class LongTermMemory:
    def __init__(self, es_client, embedding_model):
        self.es = es_client
        self.embedding = embedding_model
    
    async def store(
        self,
        user_id: str,
        content: str,
        memory_type: str = "fact",  # fact, preference, goal, event
        importance: float = 1.0,
        metadata: dict | None = None
    ) -> str:
        """
        存储记忆
        
        Returns:
            memory_id: 记忆ID
        """
        pass
    
    async def retrieve(
        self,
        user_id: str,
        query: str,
        top_k: int = 5,
        memory_types: list[str] | None = None,
        time_range: tuple[datetime, datetime] | None = None
    ) -> list[MemoryItem]:
        """
        检索记忆
        
        Returns:
            MemoryItem列表，按相关度排序
        """
        pass
    
    async def update_importance(self, memory_id: str, importance_delta: float):
        """更新记忆重要性 (基于用户反馈)"""
        pass
    
    async def summarize_memories(
        self,
        user_id: str,
        time_range: tuple[datetime, datetime]
    ) -> str:
        """对一段时间内的记忆进行总结"""
        pass
```

**ES索引设计**:
```json
{
  "mappings": {
    "properties": {
      "user_id": { "type": "keyword" },
      "content": { "type": "text", "analyzer": "ik_max_word" },
      "content_vector": {
        "type": "dense_vector",
        "dims": 1024,
        "index": true,
        "similarity": "cosine"
      },
      "memory_type": { "type": "keyword" },
      "importance": { "type": "float" },
      "timestamp": { "type": "date" },
      "metadata": { "type": "object" }
    }
  }
}
```

**验证标准**:
- [ ] 记忆能正确存储到ES
- [ ] 记忆检索返回相关结果
- [ ] 向量检索正常工作
- [ ] 重要性评分准确

---

### Day 3-4: API接口完善

#### 任务5.2: 营养分析接口
**文件**: `app/api/nutrition.py`

**接口清单**:
- `POST /api/v1/nutrition/extract` - 营养分析 (图片/文本)
- `POST /api/v1/nutrition/batch` - 批量食物分析
- `GET /api/v1/nutrition/foods/{id}` - 获取食物详情
- `GET /api/v1/nutrition/search` - 搜索食物

**请求/响应示例**:
```http
POST /api/v1/nutrition/extract
Content-Type: application/json

{
  "image_url": "https://example.com/food.jpg",
  "text": "宫保鸡丁和一碗米饭"
}

Response:
{
  "foods": [
    {
      "name": "宫保鸡丁",
      "grams": 250,
      "confidence": 0.95
    },
    {
      "name": "米饭",
      "grams": 200,
      "confidence": 0.98
    }
  ],
  "nutrition": {
    "total": {
      "calories": 650,
      "protein": 28.5,
      "fat": 22.0,
      "carbs": 78.0,
      "sodium": 850
    }
  },
  "advice": "这顿饭热量适中，但钠含量偏高...",
  "ocr_text": "菜单：宫保鸡丁 米饭"
}
```

**验证标准**:
- [ ] 接口返回格式正确
- [ ] 图片分析流程正常
- [ ] 文本分析流程正常
- [ ] 错误处理完善

---

#### 任务5.3: 健康档案管理接口完善
**文件**: `app/api/health.py` (完善现有接口)

**接口清单** (已有基础，需完善):
- `GET /api/v1/health/profile` - 获取健康档案
- `POST /api/v1/health/import` - 批量导入健康数据
- `DELETE /api/v1/health/records` - 删除健康数据

**新增接口**:
- `GET /api/v1/health/summary` - 获取健康数据摘要 (统计信息)
- `GET /api/v1/health/trends` - 获取健康趋势分析
- `GET /api/v1/health/export` - 导出健康数据

**验证标准**:
- [ ] 所有接口正常工作
- [ ] 数据导入导出正确
- [ ] 统计分析准确

---

### Day 5: 外部API工具实现

#### 任务5.4: 外部API工具实现
**文件**: `app/tools/external_apis.py`

**功能要求**:
1. OpenAQ空气质量API封装
2. OpenWeatherMap天气API封装
3. TomTom交通API封装
4. API结果缓存与降级

**接口定义**:
```python
class AirQualityTool:
    """空气质量查询工具"""
    
    def __init__(self, api_key: str | None = None):
        self.api_key = api_key
        self.cache = RedisCache(prefix="aq:", ttl=1800)  # 30分钟缓存
    
    async def fetch(self, lat: float, lon: float) -> AirQualityData:
        """
        获取空气质量数据
        
        Args:
            lat: 纬度
            lon: 经度
            
        Returns:
            AirQualityData:
                - aqi: AQI指数
                - pm25: PM2.5浓度
                - pm10: PM10浓度
                - o3: 臭氧浓度
                - no2: 二氧化氮浓度
                - level: 等级 (excellent/good/moderate/unhealthy)
                - station: 监测站点
                - updated_at: 更新时间
        """
        # 先检查缓存
        cache_key = f"{lat:.2f},{lon:.2f}"
        cached = await self.cache.get(cache_key)
        if cached:
            return AirQualityData.parse_raw(cached)
        
        # 调用API
        try:
            data = await self._call_openaq(lat, lon)
            await self.cache.set(cache_key, data.json())
            return data
        except Exception as e:
            logger.error(f"Failed to fetch air quality: {e}")
            # 返回降级数据
            return self._get_fallback_data()

class WeatherTool:
    """天气查询工具"""
    
    async def fetch(self, lat: float, lon: float) -> WeatherData:
        """获取天气数据"""
        pass

class TrafficTool:
    """交通查询工具"""
    
    async def fetch(self, lat: float, lon: float) -> TrafficData:
        """获取交通数据"""
        pass
```

**验证标准**:
- [ ] 能正确获取外部API数据
- [ ] 缓存机制正常工作
- [ ] API失败时有降级处理
- [ ] 处理时间<2秒

---

## 集成测试

### 测试场景

1. **营养分析完整流程**
   ```
   用户上传食物图片
   → OCR识别
   → 食物提取
   → 营养数据库查询
   → 个性化建议生成
   → 返回结果
   ```

2. **RAG知识检索**
   ```
   用户健康咨询
   → 查询向量化
   → ES向量检索
   → 重排序
   → 返回相关医学知识
   ```

3. **环境感知**
   ```
   用户询问空气质量
   → 解析位置
   → 调用OpenAQ API
   → 评估健康风险
   → 生成预警建议
   ```

---

## 交付物清单

### 代码文件
1. `app/memory/long_term_memory.py` - 中长期记忆实现
2. `app/rag/retriever.py` - RAG检索器
3. `app/rag/reranker.py` - 重排序器
4. `app/rag/knowledge_base.py` - 知识库管理
5. `app/agents/environment_agent.py` - 环境感知Agent
6. `app/agents/exercise_agent.py` - 运动规划Agent
7. `app/agents/graphs/environment_graph.py` - 环境Agent状态机
8. `app/agents/graphs/exercise_graph.py` - 运动Agent状态机
9. `app/api/nutrition.py` - 营养分析接口
10. `app/api/health.py` - 健康档案接口(完善)
11. `app/tools/external_apis.py` - 外部API工具

### 脚本文件
1. `scripts/init_knowledge_base.py` - 知识库初始化
2. `scripts/import_nutrition_data.py` - 营养数据导入

### 测试文件
1. `tests/test_long_term_memory.py` - 中长期记忆测试
2. `tests/test_rag.py` - RAG检索测试
3. `tests/test_environment_agent.py` - 环境Agent测试
4. `tests/test_exercise_agent.py` - 运动Agent测试
5. `tests/test_nutrition_api.py` - 营养接口测试
6. `tests/test_external_apis.py` - 外部API工具测试

---

## 时间线总结

| 天数 | 任务 | 输出 |
|------|------|------|
| Day 1-2 | 中长期记忆实现 | `long_term_memory.py` |
| Day 3-4 | RAG检索器与知识库 | `retriever.py`, `knowledge_base.py` |
| Day 5 | 外部API工具 | `external_apis.py` |
| Day 6-7 | 环境感知Agent | `environment_agent.py` |
| Day 8-9 | 运动规划Agent | `exercise_agent.py` |
| Day 10 | 营养分析接口与测试 | `nutrition.py`, tests |

---

## 下一步

Phase 2完成后，进入Phase 3: H5前端开发

---

*本文档由 AI 助手根据技术方案文档生成，用于指导 Phase 2 开发工作。*
