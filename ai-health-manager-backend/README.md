# AI健康管家 - 后端服务

基于 FastAPI + LangGraph 的智能健康咨询系统后端。

## 功能特性

- 🔐 **JWT 认证** - 安全的用户注册/登录
- 💬 **智能对话** - 基于 LangGraph 的多轮对话管理
- 🧠 **健康顾问** - 专业的健康知识问答
- 📚 **RAG 检索** - 基于 TF-IDF 的本地知识检索
- 📝 **会话管理** - 对话历史记录与上下文维护
- 👤 **用户画像** - 健康档案自动提取与更新

## 技术栈

- **Web 框架**: FastAPI
- **数据库**: SQLite + SQLAlchemy 2.0 (async)
- **AI 框架**: LangGraph + LangChain
- **LLM**: DeepSeek API (OpenAI-compatible)
- **RAG**: scikit-learn (TF-IDF) + jieba (中文分词)
- **认证**: python-jose + passlib

## 快速开始

### 1. 环境准备

```bash
# 克隆项目
cd ai-health-manager-backend

# 创建虚拟环境
python -m venv .venv
source .venv/bin/activate  # Linux/Mac
# .venv\Scripts\activate  # Windows

# 安装依赖
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### 2. 配置环境变量

```bash
cp .env.example .env
# 编辑 .env 文件，填写必要的配置
```

必需的环境变量：

```env
# DeepSeek API 配置
DEEPSEEK_API_KEY=your_deepseek_api_key
DEEPSEEK_BASE_URL=https://api.deepseek.com
DEEPSEEK_MODEL=deepseek-chat

# JWT 配置
JWT_SECRET_KEY=your-secret-key-here
JWT_ALGORITHM=HS256
JWT_EXPIRE_HOURS=24

# 数据库配置
DATABASE_URL=sqlite+aiosqlite:///./data/app.db
```

### 3. 运行服务

```bash
# 开发模式
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# 生产模式
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

### 4. 访问 API 文档

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## API 端点

### 认证

| 方法 | 端点 | 描述 |
|------|------|------|
| POST | `/api/v1/auth/register` | 用户注册 |
| POST | `/api/v1/auth/login` | 用户登录 |

### 聊天

| 方法 | 端点 | 描述 |
|------|------|------|
| POST | `/api/v1/chat/send` | 发送消息 |
| POST | `/api/v1/chat/suggestions` | 获取建议问题 |
| GET | `/api/v1/chat/history/{session_id}` | 获取聊天历史 |

## 项目结构

```
ai-health-manager-backend/
├── app/
│   ├── agents/              # Agent implementations
│   │   ├── base.py          # Base agent class
│   │   ├── health_advisor/  # Health Advisor Agent
│   │   │   ├── agent.py     # Agent implementation
│   │   │   ├── nodes/       # LangGraph nodes
│   │   │   ├── prompts.py   # System prompts
│   │   │   └── state.py     # State definition
│   │   ├── orchestrator.py  # Agent orchestrator
│   │   └── registry.py      # Agent registry
│   ├── api/                 # API layer
│   │   ├── v1/              # API v1
│   │   │   ├── auth_routes.py
│   │   │   ├── chat_routes.py
│   │   │   └── router.py
│   │   ├── auth.py          # JWT helpers
│   │   └── deps.py          # Dependencies
│   ├── config.py            # Configuration
│   ├── llm/                 # LLM clients
│   │   └── deepseek.py      # DeepSeek client
│   ├── main.py              # FastAPI app
│   ├── memory/              # Memory management
│   │   ├── long_term.py     # Long-term memory
│   │   ├── profile.py       # Profile manager
│   │   └── short_term.py    # Short-term memory
│   ├── models/              # Database models
│   │   ├── chat.py          # Chat models
│   │   ├── database.py      # DB setup
│   │   ├── profile.py       # Profile model
│   │   └── user.py          # User model
│   ├── rag/                 # RAG implementation
│   │   └── retriever.py     # TF-IDF retriever
│   └── schemas/             # Pydantic schemas
│       └── auth.py          # Auth schemas
├── data/                    # Data directory
├── tests/                   # Tests
│   ├── conftest.py          # Test fixtures
│   ├── test_agents.py
│   ├── test_auth.py
│   ├── test_chat.py
│   ├── test_config.py
│   ├── test_health_advisor.py
│   ├── test_llm.py
│   ├── test_memory.py
│   └── test_models.py
├── .env                     # Environment variables
├── .env.example           # Example env file
├── .gitignore
├── pyproject.toml         # Pytest config
├── README.md              # This file
└── requirements.txt       # Dependencies
```

## 测试

运行所有测试：

```bash
pytest -v
```

运行特定测试文件：

```bash
pytest tests/test_auth.py -v
pytest tests/test_health_advisor.py -v
```

生成覆盖率报告：

```bash
pytest --cov=app --cov-report=html
```

## 部署

### Docker 部署

```bash
# 构建镜像
docker build -t ai-health-manager .

# 运行容器
docker run -d \
  -p 8000:8000 \
  -e DEEPSEEK_API_KEY=your_key \
  -e JWT_SECRET_KEY=your_secret \
  ai-health-manager
```

### 生产环境注意事项

1. **安全性**
   - 使用 HTTPS
   - 设置强密码和密钥
   - 启用 CORS 限制
   - 添加速率限制

2. **性能**
   - 使用 Redis 缓存
   - 启用连接池
   - 使用异步数据库操作
   - 添加负载均衡

3. **监控**
   - 启用日志记录
   - 添加性能监控
   - 设置告警机制
   - 定期备份数据

## 贡献

1. Fork 项目
2. 创建功能分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送分支 (`git push origin feature/AmazingFeature`)
5. 创建 Pull Request

## 许可证

[MIT License](LICENSE)

## 联系方式

- 项目主页: https://github.com/yourusername/ai-health-manager
- 问题反馈: https://github.com/yourusername/ai-health-manager/issues
- 邮箱: your.email@example.com

---

**免责声明**: 本系统提供的健康信息仅供参考，不能替代专业医疗建议。如有健康问题，请咨询专业医生。
