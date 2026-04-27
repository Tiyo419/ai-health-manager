# AI健康管家后端MVP Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build the backend MVP for AI健康管家 — a FastAPI server with a LangGraph-based Health Advisor Agent that handles health consultations via chat, backed by SQLite, in-memory caching, and local TF-IDF RAG.

**Architecture:** FastAPI receives chat requests, authenticates via JWT, and invokes a LangGraph state machine (HealthAdvisorAgent). The state machine loads user context, classifies intent, optionally retrieves RAG knowledge, generates a reply via DeepSeek V3, and post-processes with disclaimers and suggested questions. User profiles are auto-extracted from conversations asynchronously.

**Tech Stack:** Python 3.11+, FastAPI, LangChain, LangGraph, SQLAlchemy (SQLite), DeepSeek V3 API, jieba + scikit-learn (TF-IDF RAG), python-jose (JWT), passlib (bcrypt)

---

## File Structure

```
ai-health-manager-backend/
├── app/
│   ├── __init__.py
│   ├── main.py                        # FastAPI app factory, middleware, router mount
│   ├── config.py                      # Pydantic Settings, env vars
│   ├── api/
│   │   ├── __init__.py
│   │   ├── deps.py                    # get_db, get_current_user dependencies
│   │   ├── auth.py                    # JWT create/verify helpers
│   │   └── v1/
│   │       ├── __init__.py
│   │       ├── router.py              # include all v1 sub-routers
│   │       ├── auth_routes.py         # POST /auth/register, /auth/login
│   │       ├── chat.py                # POST /chat
│   │       └── suggestions.py         # GET /suggestions
│   ├── models/
│   │   ├── __init__.py
│   │   ├── database.py                # engine, SessionLocal, Base, init_db()
│   │   ├── user.py                    # User ORM model
│   │   ├── profile.py                 # UserProfile ORM model
│   │   └── chat.py                    # ChatSession, ChatMessage ORM models
│   ├── schemas/
│   │   ├── __init__.py
│   │   ├── auth.py                    # RegisterRequest, LoginRequest, AuthResponse
│   │   ├── chat.py                    # ChatRequest, ChatResponse, AgentTrace
│   │   └── common.py                  # SuggestionItem, SuggestionsResponse
│   ├── llm/
│   │   ├── __init__.py
│   │   └── deepseek.py                # DeepSeekClient: chat(), json_chat()
│   ├── memory/
│   │   ├── __init__.py
│   │   ├── short_term.py              # ShortTermMemory (in-memory dict)
│   │   ├── long_term.py               # LongTermMemory (SQLite queries)
│   │   └── profile.py                 # ProfileManager: load, extract, merge
│   ├── rag/
│   │   ├── __init__.py
│   │   ├── retriever.py               # LocalRAGRetriever: index(), search()
│   │   └── knowledge_base/
│   │       └── general_health.md      # Seed knowledge file
│   ├── agents/
│   │   ├── __init__.py
│   │   ├── base.py                    # BaseAgent ABC
│   │   ├── registry.py                # AgentRegistry singleton
│   │   ├── orchestrator.py            # AgentOrchestrator (stub for MVP)
│   │   └── health_advisor/
│   │       ├── __init__.py
│   │       ├── state.py               # HealthAdvisorState TypedDict
│   │       ├── prompts.py             # All prompt templates
│   │       ├── nodes.py               # Node functions
│   │       └── graph.py               # build_health_advisor_graph()
│   └── tools/
│       ├── __init__.py
│       ├── registry.py                # ToolRegistry
│       └── knowledge_search.py        # knowledge_search LangChain Tool
├── tests/
│   ├── __init__.py
│   ├── conftest.py                    # fixtures: test client, db session, auth token
│   ├── test_config.py
│   ├── test_models.py
│   ├── test_auth.py
│   ├── test_llm.py
│   ├── test_memory.py
│   ├── test_rag.py
│   ├── test_agents.py
│   └── test_chat_api.py
├── data/                              # runtime SQLite db (gitignored)
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

---

### Task 1: Project Scaffolding & Configuration

**Files:**
- Create: `ai-health-manager-backend/requirements.txt`
- Create: `ai-health-manager-backend/.env.example`
- Create: `ai-health-manager-backend/.gitignore`
- Create: `ai-health-manager-backend/app/__init__.py`
- Create: `ai-health-manager-backend/app/config.py`
- Create: `ai-health-manager-backend/tests/__init__.py`
- Create: `ai-health-manager-backend/tests/conftest.py`
- Create: `ai-health-manager-backend/tests/test_config.py`

- [ ] **Step 1: Create requirements.txt**

```
fastapi>=0.104.0
uvicorn[standard]>=0.24.0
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
pytest>=7.4.0
pytest-asyncio>=0.21.0
httpx>=0.25.0
```

- [ ] **Step 2: Create .env.example**

```
DEEPSEEK_API_KEY=your_deepseek_api_key_here
DEEPSEEK_BASE_URL=https://api.deepseek.com
DEEPSEEK_MODEL=deepseek-chat
JWT_SECRET_KEY=change-this-to-a-random-secret
JWT_ALGORITHM=HS256
JWT_EXPIRE_HOURS=24
DATABASE_URL=sqlite+aiosqlite:///./data/health.db
RATE_LIMIT_GENERAL=100
RATE_LIMIT_WINDOW_MINUTES=15
RATE_LIMIT_LLM=20
RATE_LIMIT_LLM_WINDOW_MINUTES=60
```

- [ ] **Step 3: Create .gitignore**

```
__pycache__/
*.py[cod]
.env
data/
*.db
.venv/
venv/
.pytest_cache/
```

- [ ] **Step 4: Create app/__init__.py (empty) and app/config.py**

`app/__init__.py`: empty file

`app/config.py`:
```python
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # DeepSeek
    deepseek_api_key: str = ""
    deepseek_base_url: str = "https://api.deepseek.com"
    deepseek_model: str = "deepseek-chat"

    # JWT
    jwt_secret_key: str = "dev-secret-key-change-in-production"
    jwt_algorithm: str = "HS256"
    jwt_expire_hours: int = 24

    # Database
    database_url: str = "sqlite+aiosqlite:///./data/health.db"

    # Rate limiting
    rate_limit_general: int = 100
    rate_limit_window_minutes: int = 15
    rate_limit_llm: int = 20
    rate_limit_llm_window_minutes: int = 60

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


settings = Settings()
```

- [ ] **Step 5: Write failing test for config**

`tests/__init__.py`: empty file

`tests/conftest.py`:
```python
import os
import pytest

os.environ["DEEPSEEK_API_KEY"] = "test-key"
os.environ["JWT_SECRET_KEY"] = "test-secret"
os.environ["DATABASE_URL"] = "sqlite+aiosqlite:///./data/test.db"
```

`tests/test_config.py`:
```python
from app.config import Settings


def test_settings_loads_defaults():
    s = Settings(deepseek_api_key="k", jwt_secret_key="s")
    assert s.deepseek_base_url == "https://api.deepseek.com"
    assert s.jwt_algorithm == "HS256"
    assert s.jwt_expire_hours == 24
    assert s.rate_limit_general == 100


def test_settings_override():
    s = Settings(
        deepseek_api_key="k",
        jwt_secret_key="s",
        jwt_expire_hours=48,
    )
    assert s.jwt_expire_hours == 48
```

- [ ] **Step 6: Install dependencies and run test**

Run:
```bash
cd ai-health-manager-backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
pytest tests/test_config.py -v
```
Expected: 2 tests PASS

- [ ] **Step 7: Commit**

```bash
git init
git add .
git commit -m "feat: project scaffolding with config and dependencies"
```

---

### Task 2: Database Models & Init

**Files:**
- Create: `ai-health-manager-backend/app/models/__init__.py`
- Create: `ai-health-manager-backend/app/models/database.py`
- Create: `ai-health-manager-backend/app/models/user.py`
- Create: `ai-health-manager-backend/app/models/profile.py`
- Create: `ai-health-manager-backend/app/models/chat.py`
- Create: `ai-health-manager-backend/tests/test_models.py`

- [ ] **Step 1: Create database.py**

`app/models/__init__.py`: empty file

`app/models/database.py`:
```python
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase

from app.config import settings

engine = create_async_engine(settings.database_url, echo=False)
async_session = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def get_session() -> AsyncSession:
    async with async_session() as session:
        yield session
```

- [ ] **Step 2: Create user.py model**

`app/models/user.py`:
```python
import uuid
from datetime import datetime, timezone

from sqlalchemy import String, DateTime
from sqlalchemy.orm import Mapped, mapped_column

from app.models.database import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    username: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(128), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=lambda: datetime.now(timezone.utc)
    )
```

- [ ] **Step 3: Create profile.py model**

`app/models/profile.py`:
```python
import uuid
from datetime import datetime, timezone

from sqlalchemy import String, Integer, DateTime, JSON, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from app.models.database import Base


class UserProfile(Base):
    __tablename__ = "user_profiles"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"), unique=True, nullable=False)
    basic_info: Mapped[dict] = mapped_column(JSON, default=dict)
    health_status: Mapped[dict] = mapped_column(JSON, default=dict)
    lifestyle: Mapped[dict] = mapped_column(JSON, default=dict)
    health_goals: Mapped[list] = mapped_column(JSON, default=list)
    diet_preferences: Mapped[dict] = mapped_column(JSON, default=dict)
    version: Mapped[int] = mapped_column(Integer, default=1)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc)
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=lambda: datetime.now(timezone.utc)
    )
```

- [ ] **Step 4: Create chat.py models**

`app/models/chat.py`:
```python
import uuid
from datetime import datetime, timezone

from sqlalchemy import String, Text, DateTime, JSON, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from app.models.database import Base


class ChatSession(Base):
    __tablename__ = "chat_sessions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=lambda: datetime.now(timezone.utc)
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc)
    )


class ChatMessage(Base):
    __tablename__ = "chat_messages"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    session_id: Mapped[str] = mapped_column(String(36), ForeignKey("chat_sessions.id"), nullable=False)
    role: Mapped[str] = mapped_column(String(20), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    attachments: Mapped[list] = mapped_column(JSON, default=list)
    citations: Mapped[list] = mapped_column(JSON, default=list)
    suggested_questions: Mapped[list] = mapped_column(JSON, default=list)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=lambda: datetime.now(timezone.utc)
    )
```

- [ ] **Step 5: Write failing test for models**

`tests/test_models.py`:
```python
import pytest
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker

from app.models.database import Base
from app.models.user import User
from app.models.profile import UserProfile
from app.models.chat import ChatSession, ChatMessage

TEST_DB_URL = "sqlite+aiosqlite:///:memory:"


@pytest.fixture
async def db_session():
    engine = create_async_engine(TEST_DB_URL)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    session_factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    async with session_factory() as session:
        yield session
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    await engine.dispose()


@pytest.mark.asyncio
async def test_create_user(db_session):
    user = User(username="testuser", password_hash="hashed")
    db_session.add(user)
    await db_session.commit()
    result = await db_session.execute(select(User).where(User.username == "testuser"))
    found = result.scalar_one()
    assert found.username == "testuser"
    assert found.id is not None


@pytest.mark.asyncio
async def test_create_profile(db_session):
    user = User(username="testuser2", password_hash="hashed")
    db_session.add(user)
    await db_session.commit()
    profile = UserProfile(
        user_id=user.id,
        basic_info={"age": 28, "gender": "male"},
        health_status={"chronic_diseases": ["高血压"]},
    )
    db_session.add(profile)
    await db_session.commit()
    result = await db_session.execute(select(UserProfile).where(UserProfile.user_id == user.id))
    found = result.scalar_one()
    assert found.basic_info["age"] == 28
    assert "高血压" in found.health_status["chronic_diseases"]


@pytest.mark.asyncio
async def test_create_chat_session_and_message(db_session):
    user = User(username="testuser3", password_hash="hashed")
    db_session.add(user)
    await db_session.commit()
    session = ChatSession(user_id=user.id)
    db_session.add(session)
    await db_session.commit()
    msg = ChatMessage(session_id=session.id, role="user", content="你好")
    db_session.add(msg)
    await db_session.commit()
    result = await db_session.execute(select(ChatMessage).where(ChatMessage.session_id == session.id))
    found = result.scalar_one()
    assert found.content == "你好"
    assert found.role == "user"
```

- [ ] **Step 6: Run tests**

Run: `pytest tests/test_models.py -v`
Expected: 3 tests PASS

- [ ] **Step 7: Commit**

```bash
git add app/models/ tests/test_models.py
git commit -m "feat: database models for users, profiles, chat sessions and messages"
```

---

### Task 3: JWT Auth & User Registration/Login

**Files:**
- Create: `ai-health-manager-backend/app/api/__init__.py`
- Create: `ai-health-manager-backend/app/api/auth.py`
- Create: `ai-health-manager-backend/app/api/deps.py`
- Create: `ai-health-manager-backend/app/api/v1/__init__.py`
- Create: `ai-health-manager-backend/app/api/v1/auth_routes.py`
- Create: `ai-health-manager-backend/app/api/v1/router.py`
- Create: `ai-health-manager-backend/app/schemas/__init__.py`
- Create: `ai-health-manager-backend/app/schemas/auth.py`
- Create: `ai-health-manager-backend/app/main.py`
- Create: `ai-health-manager-backend/tests/test_auth.py`

- [ ] **Step 1: Create schemas/auth.py**

`app/schemas/__init__.py`: empty file

`app/schemas/auth.py`:
```python
from pydantic import BaseModel, Field


class RegisterRequest(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    password: str = Field(..., min_length=6, max_length=100)


class LoginRequest(BaseModel):
    username: str
    password: str


class AuthResponse(BaseModel):
    user_id: str
    username: str
    token: str
```

- [ ] **Step 2: Create api/auth.py (JWT helpers)**

`app/api/__init__.py`: empty file

`app/api/auth.py`:
```python
from datetime import datetime, timedelta, timezone

from jose import jwt, JWTError
from passlib.context import CryptContext

from app.config import settings

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(plain: str, hashed: str) -> bool:
    return pwd_context.verify(plain, hashed)


def create_access_token(user_id: str) -> str:
    expire = datetime.now(timezone.utc) + timedelta(hours=settings.jwt_expire_hours)
    payload = {"sub": user_id, "exp": expire}
    return jwt.encode(payload, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)


def decode_access_token(token: str) -> str | None:
    """Returns user_id or None if invalid."""
    try:
        payload = jwt.decode(token, settings.jwt_secret_key, algorithms=[settings.jwt_algorithm])
        return payload.get("sub")
    except JWTError:
        return None
```

- [ ] **Step 3: Create api/deps.py**

`app/api/deps.py`:
```python
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.auth import decode_access_token
from app.models.database import get_session
from app.models.user import User

security = HTTPBearer()


async def get_db(session: AsyncSession = Depends(get_session)):
    yield session


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: AsyncSession = Depends(get_db),
) -> User:
    user_id = decode_access_token(credentials.credentials)
    if not user_id:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found")
    return user
```

- [ ] **Step 4: Create auth_routes.py**

`app/api/v1/__init__.py`: empty file

`app/api/v1/auth_routes.py`:
```python
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.auth import hash_password, verify_password, create_access_token
from app.api.deps import get_db
from app.models.user import User
from app.models.profile import UserProfile
from app.schemas.auth import RegisterRequest, LoginRequest, AuthResponse

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=AuthResponse)
async def register(req: RegisterRequest, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.username == req.username))
    if result.scalar_one_or_none():
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Username already exists")
    user = User(username=req.username, password_hash=hash_password(req.password))
    db.add(user)
    await db.flush()
    profile = UserProfile(user_id=user.id)
    db.add(profile)
    await db.commit()
    token = create_access_token(user.id)
    return AuthResponse(user_id=user.id, username=user.username, token=token)


@router.post("/login", response_model=AuthResponse)
async def login(req: LoginRequest, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.username == req.username))
    user = result.scalar_one_or_none()
    if not user or not verify_password(req.password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
    token = create_access_token(user.id)
    return AuthResponse(user_id=user.id, username=user.username, token=token)
```

- [ ] **Step 5: Create v1/router.py and main.py**

`app/api/v1/router.py`:
```python
from fastapi import APIRouter

from app.api.v1.auth_routes import router as auth_router

v1_router = APIRouter(prefix="/api/v1")
v1_router.include_router(auth_router)
```

`app/main.py`:
```python
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.router import v1_router
from app.models.database import init_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield


app = FastAPI(title="AI健康管家", version="0.1.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(v1_router)
```

- [ ] **Step 6: Write failing tests**

`tests/test_auth.py`:
```python
import pytest
from httpx import AsyncClient, ASGITransport

from app.main import app
from app.models.database import Base, engine


@pytest.fixture(autouse=True)
async def setup_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest.fixture
async def client():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as c:
        yield c


@pytest.mark.asyncio
async def test_register(client):
    resp = await client.post("/api/v1/auth/register", json={"username": "alice", "password": "secret123"})
    assert resp.status_code == 200
    data = resp.json()
    assert data["username"] == "alice"
    assert "token" in data
    assert "user_id" in data


@pytest.mark.asyncio
async def test_register_duplicate(client):
    await client.post("/api/v1/auth/register", json={"username": "bob", "password": "secret123"})
    resp = await client.post("/api/v1/auth/register", json={"username": "bob", "password": "secret123"})
    assert resp.status_code == 409


@pytest.mark.asyncio
async def test_login(client):
    await client.post("/api/v1/auth/register", json={"username": "carol", "password": "secret123"})
    resp = await client.post("/api/v1/auth/login", json={"username": "carol", "password": "secret123"})
    assert resp.status_code == 200
    assert "token" in resp.json()


@pytest.mark.asyncio
async def test_login_wrong_password(client):
    await client.post("/api/v1/auth/register", json={"username": "dave", "password": "secret123"})
    resp = await client.post("/api/v1/auth/login", json={"username": "dave", "password": "wrong"})
    assert resp.status_code == 401
```

- [ ] **Step 7: Run tests**

Run: `pytest tests/test_auth.py -v`
Expected: 4 tests PASS

- [ ] **Step 8: Commit**

```bash
git add app/api/ app/schemas/ app/main.py tests/test_auth.py
git commit -m "feat: JWT auth with register and login endpoints"
```

---

### Task 4: DeepSeek LLM Client

**Files:**
- Create: `ai-health-manager-backend/app/llm/__init__.py`
- Create: `ai-health-manager-backend/app/llm/deepseek.py`
- Create: `ai-health-manager-backend/tests/test_llm.py`

- [ ] **Step 1: Create llm/deepseek.py**

`app/llm/__init__.py`: empty file

`app/llm/deepseek.py`:
```python
import json
import logging

from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage

from app.config import settings

logger = logging.getLogger(__name__)


class DeepSeekClient:
    def __init__(self):
        self.llm = ChatOpenAI(
            model=settings.deepseek_model,
            openai_api_key=settings.deepseek_api_key,
            openai_api_base=settings.deepseek_base_url,
            temperature=0.7,
            max_tokens=2048,
        )

    async def chat(self, system_prompt: str, user_message: str) -> str:
        """Send a chat message and return the text response."""
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=user_message),
        ]
        response = await self.llm.ainvoke(messages)
        return response.content

    async def json_chat(self, system_prompt: str, user_message: str) -> dict:
        """Send a chat message and parse the response as JSON."""
        raw = await self.chat(system_prompt, user_message)
        # Strip markdown code fences if present
        text = raw.strip()
        if text.startswith("```"):
            lines = text.split("\n")
            lines = [l for l in lines if not l.strip().startswith("```")]
            text = "\n".join(lines)
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            logger.warning("Failed to parse LLM JSON response: %s", text[:200])
            return {"raw_response": raw}


deepseek_client = DeepSeekClient()
```

- [ ] **Step 2: Write test (mocked)**

`tests/test_llm.py`:
```python
import pytest
from unittest.mock import AsyncMock, patch

from app.llm.deepseek import DeepSeekClient


@pytest.fixture
def client():
    return DeepSeekClient()


@pytest.mark.asyncio
async def test_chat(client):
    mock_response = AsyncMock()
    mock_response.content = "你好，我是AI健康管家"
    with patch.object(client.llm, "ainvoke", return_value=mock_response):
        result = await client.chat("你是健康顾问", "你好")
        assert "AI健康管家" in result


@pytest.mark.asyncio
async def test_json_chat_valid(client):
    mock_response = AsyncMock()
    mock_response.content = '{"intent": "general_health", "safety_flag": null}'
    with patch.object(client.llm, "ainvoke", return_value=mock_response):
        result = await client.json_chat("分类意图", "我头疼")
        assert result["intent"] == "general_health"


@pytest.mark.asyncio
async def test_json_chat_with_code_fence(client):
    mock_response = AsyncMock()
    mock_response.content = '```json\n{"intent": "nutrition"}\n```'
    with patch.object(client.llm, "ainvoke", return_value=mock_response):
        result = await client.json_chat("分类意图", "分析食物")
        assert result["intent"] == "nutrition"


@pytest.mark.asyncio
async def test_json_chat_invalid_json(client):
    mock_response = AsyncMock()
    mock_response.content = "这不是JSON"
    with patch.object(client.llm, "ainvoke", return_value=mock_response):
        result = await client.json_chat("分类意图", "你好")
        assert "raw_response" in result
```

- [ ] **Step 3: Run tests**

Run: `pytest tests/test_llm.py -v`
Expected: 4 tests PASS

- [ ] **Step 4: Commit**

```bash
git add app/llm/ tests/test_llm.py
git commit -m "feat: DeepSeek LLM client with chat and json_chat methods"
```

---

### Task 5: Memory System (Short-term + Profile Manager)

**Files:**
- Create: `ai-health-manager-backend/app/memory/__init__.py`
- Create: `ai-health-manager-backend/app/memory/short_term.py`
- Create: `ai-health-manager-backend/app/memory/long_term.py`
- Create: `ai-health-manager-backend/app/memory/profile.py`
- Create: `ai-health-manager-backend/tests/test_memory.py`

- [ ] **Step 1: Create memory/short_term.py**

`app/memory/__init__.py`: empty file

`app/memory/short_term.py`:
```python
from collections import defaultdict


class ShortTermMemory:
    """In-memory short-term memory. Stores last N messages per session."""

    def __init__(self, max_turns: int = 10):
        self.max_turns = max_turns
        self._store: dict[str, list[dict]] = defaultdict(list)

    def add_message(self, session_id: str, role: str, content: str):
        messages = self._store[session_id]
        messages.append({"role": role, "content": content})
        if len(messages) > self.max_turns * 2:
            self._store[session_id] = messages[-(self.max_turns * 2):]

    def get_history(self, session_id: str) -> list[dict]:
        return list(self._store[session_id])

    def clear(self, session_id: str):
        self._store.pop(session_id, None)


short_term_memory = ShortTermMemory()
```

- [ ] **Step 2: Create memory/long_term.py**

`app/memory/long_term.py`:
```python
from datetime import datetime, timedelta, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.chat import ChatMessage, ChatSession


class LongTermMemory:
    """SQLite-backed medium/long-term memory."""

    async def get_recent_messages(
        self, db: AsyncSession, user_id: str, days: int = 30, limit: int = 50
    ) -> list[dict]:
        cutoff = datetime.now(timezone.utc) - timedelta(days=days)
        stmt = (
            select(ChatMessage)
            .join(ChatSession, ChatMessage.session_id == ChatSession.id)
            .where(ChatSession.user_id == user_id)
            .where(ChatMessage.created_at >= cutoff)
            .order_by(ChatMessage.created_at.desc())
            .limit(limit)
        )
        result = await db.execute(stmt)
        messages = result.scalars().all()
        return [
            {"role": m.role, "content": m.content, "created_at": str(m.created_at)}
            for m in reversed(messages)
        ]


long_term_memory = LongTermMemory()
```

- [ ] **Step 3: Create memory/profile.py**

`app/memory/profile.py`:
```python
import logging
from concurrent.futures import ThreadPoolExecutor

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.profile import UserProfile

logger = logging.getLogger(__name__)
_executor = ThreadPoolExecutor(max_workers=2)


def merge_profile(current: dict, extracted: dict) -> dict:
    """Merge extracted fields into current profile using documented merge strategy."""
    for field, value in extracted.items():
        if field not in current:
            current[field] = value
        elif isinstance(value, list):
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
            if not isinstance(current[field], dict):
                current[field] = value
            else:
                current[field] = merge_profile(current[field], value)
        else:
            current[field] = value
    return current


class ProfileManager:
    async def load_profile(self, db: AsyncSession, user_id: str) -> dict:
        result = await db.execute(select(UserProfile).where(UserProfile.user_id == user_id))
        profile = result.scalar_one_or_none()
        if not profile:
            return {}
        return {
            "basic_info": profile.basic_info or {},
            "health_status": profile.health_status or {},
            "lifestyle": profile.lifestyle or {},
            "health_goals": profile.health_goals or [],
            "diet_preferences": profile.diet_preferences or {},
        }

    async def update_profile(self, db: AsyncSession, user_id: str, extracted: dict):
        result = await db.execute(select(UserProfile).where(UserProfile.user_id == user_id))
        profile = result.scalar_one_or_none()
        if not profile:
            return
        for section, fields in extracted.items():
            if section == "basic_info":
                profile.basic_info = merge_profile(profile.basic_info or {}, fields)
            elif section == "health_status":
                profile.health_status = merge_profile(profile.health_status or {}, fields)
            elif section == "lifestyle":
                profile.lifestyle = merge_profile(profile.lifestyle or {}, fields)
            elif section == "health_goals":
                profile.health_goals = fields if isinstance(fields, list) else profile.health_goals
            elif section == "diet_preferences":
                profile.diet_preferences = merge_profile(profile.diet_preferences or {}, fields)
        profile.version = (profile.version or 0) + 1
        await db.commit()


profile_manager = ProfileManager()
```

- [ ] **Step 4: Write failing tests**

`tests/test_memory.py`:
```python
import pytest
from app.memory.short_term import ShortTermMemory
from app.memory.profile import merge_profile


def test_short_term_add_and_get():
    mem = ShortTermMemory(max_turns=3)
    mem.add_message("s1", "user", "hello")
    mem.add_message("s1", "assistant", "hi")
    history = mem.get_history("s1")
    assert len(history) == 2
    assert history[0]["role"] == "user"


def test_short_term_truncation():
    mem = ShortTermMemory(max_turns=2)
    for i in range(10):
        mem.add_message("s1", "user", f"msg{i}")
    history = mem.get_history("s1")
    assert len(history) == 4  # max_turns * 2


def test_short_term_clear():
    mem = ShortTermMemory()
    mem.add_message("s1", "user", "hello")
    mem.clear("s1")
    assert mem.get_history("s1") == []


def test_merge_profile_scalar_overwrite():
    current = {"age": 28}
    extracted = {"age": 29}
    result = merge_profile(current, extracted)
    assert result["age"] == 29


def test_merge_profile_array_append():
    current = {"allergies": ["花生"]}
    extracted = {"allergies": ["+海鲜"]}
    result = merge_profile(current, extracted)
    assert "花生" in result["allergies"]
    assert "海鲜" in result["allergies"]


def test_merge_profile_array_remove():
    current = {"allergies": ["花生", "海鲜"]}
    extracted = {"allergies": ["-花生"]}
    result = merge_profile(current, extracted)
    assert "花生" not in result["allergies"]
    assert "海鲜" in result["allergies"]


def test_merge_profile_nested_dict():
    current = {"basic_info": {"age": 28, "gender": "male"}}
    extracted = {"basic_info": {"weight_kg": 72}}
    result = merge_profile(current, extracted)
    assert result["basic_info"]["age"] == 28
    assert result["basic_info"]["weight_kg"] == 72


def test_merge_profile_new_field():
    current = {}
    extracted = {"allergies": ["花生"]}
    result = merge_profile(current, extracted)
    assert result["allergies"] == ["花生"]
```

- [ ] **Step 5: Run tests**

Run: `pytest tests/test_memory.py -v`
Expected: 8 tests PASS

- [ ] **Step 6: Commit**

```bash
git add app/memory/ tests/test_memory.py
git commit -m "feat: memory system with short-term, long-term, and profile manager"
```

---

### Task 6: RAG Knowledge Retriever (Local TF-IDF)

**Files:**
- Create: `ai-health-manager-backend/app/rag/__init__.py`
- Create: `ai-health-manager-backend/app/rag/retriever.py`
- Create: `ai-health-manager-backend/app/rag/knowledge_base/general_health.md`
- Create: `ai-health-manager-backend/tests/test_rag.py`

- [ ] **Step 1: Create seed knowledge file**

`app/rag/__init__.py`: empty file

`app/rag/knowledge_base/general_health.md`:
```markdown
# 高血压管理

高血压是最常见的慢性病之一。血压持续升高会增加心脏病、中风和肾病的风险。

## 饮食建议
- 每日食盐摄入不超过5克
- 增加钾的摄入，多吃香蕉、菠菜、红薯等富钾食物
- 采用DASH饮食模式：多蔬果、全谷物、低脂乳制品
- 减少红肉和甜食的摄入
- 限制酒精摄入

来源: 中国高血压防治指南(2024修订版)

# 睡眠健康

成年人每天建议睡眠7-9小时。良好的睡眠对身体恢复和免疫功能至关重要。

## 改善睡眠的建议
- 保持规律的作息时间
- 睡前1小时避免使用电子屏幕
- 卧室保持安静、黑暗、凉爽
- 避免睡前摄入咖啡因和酒精
- 适度运动有助于改善睡眠质量，但避免睡前剧烈运动

来源: WHO睡眠卫生指南

# 运动与健康

世界卫生组织建议成年人每周至少进行150分钟中等强度有氧运动，或75分钟高强度有氧运动。

## 运动建议
- 初学者从每天步行30分钟开始
- 逐步增加运动强度和时长
- 每周至少2天进行肌肉力量训练
- 运动前做好热身，运动后做好拉伸
- 有慢性病的人群应在医生指导下运动

来源: WHO身体活动指南

# 营养均衡

均衡饮食是健康的基础。中国居民膳食指南建议每天摄入12种以上食物，每周25种以上。

## 膳食建议
- 谷薯类：每天250-400克
- 蔬菜水果：每天蔬菜300-500克，水果200-350克
- 蛋白质：鱼禽蛋瘦肉每天120-200克
- 奶制品：每天300-500毫升
- 饮水：每天1500-1700毫升

来源: 中国居民膳食指南(2022)

# 糖尿病管理

糖尿病患者需要注意血糖监测和饮食控制。

## 饮食注意事项
- 控制碳水化合物总量，选择低GI食物
- 定时定量进餐，避免暴饮暴食
- 增加膳食纤维摄入
- 运动前后监测血糖
- 随身携带糖果以防低血糖

来源: 中国2型糖尿病防治指南

# 心理健康

心理健康与身体健康同样重要。长期压力和焦虑会影响免疫系统和心血管健康。

## 减压建议
- 每天进行10-15分钟冥想或深呼吸练习
- 保持社交联系，与朋友家人交流
- 培养兴趣爱好
- 适度运动释放压力
- 如持续感到焦虑或抑郁，建议寻求专业心理咨询

来源: WHO心理健康指南
```

- [ ] **Step 2: Create rag/retriever.py**

`app/rag/retriever.py`:
```python
import os
import logging

import jieba
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

logger = logging.getLogger(__name__)

KNOWLEDGE_DIR = os.path.join(os.path.dirname(__file__), "knowledge_base")


class LocalRAGRetriever:
    def __init__(self):
        self.chunks: list[dict] = []
        self.vectorizer: TfidfVectorizer | None = None
        self.tfidf_matrix = None

    def index(self):
        """Load all markdown files and build TF-IDF index."""
        self.chunks = []
        for filename in os.listdir(KNOWLEDGE_DIR):
            if not filename.endswith(".md") or filename == "README.md":
                continue
            filepath = os.path.join(KNOWLEDGE_DIR, filename)
            with open(filepath, "r", encoding="utf-8") as f:
                content = f.read()
            source = filename.replace(".md", "")
            current_section = ""
            current_text = []
            for line in content.split("\n"):
                if line.startswith("# "):
                    if current_text:
                        self._add_chunk(source, current_section, current_text)
                    current_section = line.lstrip("# ").strip()
                    current_text = []
                elif line.startswith("## "):
                    if current_text:
                        self._add_chunk(source, current_section, current_text)
                    current_section = line.lstrip("# ").strip()
                    current_text = []
                else:
                    if line.strip():
                        current_text.append(line.strip())
            if current_text:
                self._add_chunk(source, current_section, current_text)

        if not self.chunks:
            logger.warning("No knowledge base chunks loaded")
            return

        tokenized = [" ".join(jieba.cut(c["text"])) for c in self.chunks]
        self.vectorizer = TfidfVectorizer()
        self.tfidf_matrix = self.vectorizer.fit_transform(tokenized)
        logger.info("RAG index built: %d chunks", len(self.chunks))

    def _add_chunk(self, source: str, section: str, lines: list[str]):
        text = "\n".join(lines)
        if len(text) < 10:
            return
        # Extract source citation if present
        citation = source
        for line in lines:
            if line.startswith("来源:") or line.startswith("来源："):
                citation = line.split(":", 1)[-1].split("：", 1)[-1].strip()
        self.chunks.append({"text": text, "section": section, "source": citation})

    def search(self, query: str, top_k: int = 5) -> list[dict]:
        """Search knowledge base using TF-IDF cosine similarity."""
        if not self.vectorizer or not self.chunks:
            return []
        tokenized_query = " ".join(jieba.cut(query))
        query_vec = self.vectorizer.transform([tokenized_query])
        scores = cosine_similarity(query_vec, self.tfidf_matrix).flatten()
        top_indices = scores.argsort()[-top_k:][::-1]
        results = []
        for idx in top_indices:
            if scores[idx] > 0.05:
                chunk = self.chunks[idx]
                results.append({
                    "text": chunk["text"],
                    "section": chunk["section"],
                    "source": chunk["source"],
                    "score": float(scores[idx]),
                })
        return results


rag_retriever = LocalRAGRetriever()
```

- [ ] **Step 3: Write failing tests**

`tests/test_rag.py`:
```python
import pytest
from app.rag.retriever import LocalRAGRetriever


@pytest.fixture
def retriever():
    r = LocalRAGRetriever()
    r.index()
    return r


def test_index_loads_chunks(retriever):
    assert len(retriever.chunks) > 0


def test_search_returns_results(retriever):
    results = retriever.search("高血压饮食建议")
    assert len(results) > 0
    assert any("高血压" in r["text"] or "血压" in r["text"] for r in results)


def test_search_has_source(retriever):
    results = retriever.search("睡眠")
    assert len(results) > 0
    assert all("source" in r for r in results)


def test_search_respects_top_k(retriever):
    results = retriever.search("健康", top_k=2)
    assert len(results) <= 2


def test_search_empty_query(retriever):
    results = retriever.search("")
    assert isinstance(results, list)
```

- [ ] **Step 4: Run tests**

Run: `pytest tests/test_rag.py -v`
Expected: 5 tests PASS

- [ ] **Step 5: Commit**

```bash
git add app/rag/ tests/test_rag.py
git commit -m "feat: local RAG retriever with TF-IDF and seed knowledge base"
```

---

### Task 7: Agent Infrastructure (Base, Registry, Orchestrator Stub)

**Files:**
- Create: `ai-health-manager-backend/app/agents/__init__.py`
- Create: `ai-health-manager-backend/app/agents/base.py`
- Create: `ai-health-manager-backend/app/agents/registry.py`
- Create: `ai-health-manager-backend/app/agents/orchestrator.py`
- Create: `ai-health-manager-backend/app/tools/__init__.py`
- Create: `ai-health-manager-backend/app/tools/registry.py`
- Create: `ai-health-manager-backend/app/tools/knowledge_search.py`

- [ ] **Step 1: Create agents/base.py**

`app/agents/__init__.py`: empty file

`app/agents/base.py`:
```python
from abc import ABC, abstractmethod


class BaseAgent(ABC):
    """Abstract base class for all agents."""

    @property
    @abstractmethod
    def name(self) -> str:
        """Agent name for registry."""
        ...

    @property
    @abstractmethod
    def description(self) -> str:
        """Agent description."""
        ...

    @abstractmethod
    async def invoke(self, payload: dict) -> dict:
        """Execute the agent with given payload. Returns structured result."""
        ...
```

- [ ] **Step 2: Create agents/registry.py**

`app/agents/registry.py`:
```python
import logging

from app.agents.base import BaseAgent

logger = logging.getLogger(__name__)


class AgentRegistry:
    def __init__(self):
        self._agents: dict[str, BaseAgent] = {}

    def register(self, agent: BaseAgent):
        self._agents[agent.name] = agent
        logger.info("Registered agent: %s", agent.name)

    def get(self, name: str) -> BaseAgent | None:
        return self._agents.get(name)

    def list_agents(self) -> list[str]:
        return list(self._agents.keys())


agent_registry = AgentRegistry()
```

- [ ] **Step 3: Create agents/orchestrator.py (MVP stub)**

`app/agents/orchestrator.py`:
```python
import asyncio
import logging
import time

from app.agents.registry import agent_registry

logger = logging.getLogger(__name__)

AGENT_DEPS = {
    "exercise": ["environment"],
}


class AgentOrchestrator:
    """Orchestrates sub-agent execution. MVP: stub that logs and returns empty results."""

    async def dispatch(self, tasks: list[dict], timeout: int = 30) -> list[dict]:
        """Dispatch tasks to sub-agents. Returns list of results."""
        if not tasks:
            return []

        results = []
        for task in tasks:
            agent_name = task.get("agent", "")
            agent = agent_registry.get(agent_name)
            if not agent:
                logger.warning("Agent not found: %s (MVP: sub-agents not implemented)", agent_name)
                results.append({
                    "agent": agent_name,
                    "status": "not_available",
                    "data": None,
                    "error": f"Agent '{agent_name}' is not registered (MVP: only health_advisor is implemented)",
                })
                continue
            try:
                start = time.time()
                result = await asyncio.wait_for(agent.invoke(task.get("payload", {})), timeout=timeout)
                duration = int((time.time() - start) * 1000)
                results.append({
                    "agent": agent_name,
                    "status": "success",
                    "data": result,
                    "duration_ms": duration,
                })
            except asyncio.TimeoutError:
                results.append({
                    "agent": agent_name,
                    "status": "timeout",
                    "error": f"{agent_name} timed out ({timeout}s)",
                })
            except Exception as e:
                results.append({
                    "agent": agent_name,
                    "status": "error",
                    "error": str(e),
                })
        return results


orchestrator = AgentOrchestrator()
```

- [ ] **Step 4: Create tools/registry.py and tools/knowledge_search.py**

`app/tools/__init__.py`: empty file

`app/tools/registry.py`:
```python
from langchain_core.tools import BaseTool


class ToolRegistry:
    def __init__(self):
        self._tools: dict[str, BaseTool] = {}

    def register(self, tool: BaseTool):
        self._tools[tool.name] = tool

    def get(self, name: str) -> BaseTool | None:
        return self._tools.get(name)

    def get_all(self) -> list[BaseTool]:
        return list(self._tools.values())


tool_registry = ToolRegistry()
```

`app/tools/knowledge_search.py`:
```python
from langchain_core.tools import tool

from app.rag.retriever import rag_retriever


@tool
def search_knowledge_base(query: str) -> str:
    """Search the health knowledge base for relevant information.

    Args:
        query: The health-related question to search for.

    Returns:
        Relevant knowledge base excerpts with source citations.
    """
    results = rag_retriever.search(query, top_k=3)
    if not results:
        return "未找到相关知识库内容。"
    parts = []
    for r in results:
        parts.append(f"[来源: {r['source']}]\n{r['text']}")
    return "\n\n---\n\n".join(parts)
```

- [ ] **Step 5: Commit**

```bash
git add app/agents/ app/tools/
git commit -m "feat: agent infrastructure with base class, registry, orchestrator stub, and tool registry"
```

---

### Task 8: Health Advisor Agent — State, Prompts, Nodes

**Files:**
- Create: `ai-health-manager-backend/app/agents/health_advisor/__init__.py`
- Create: `ai-health-manager-backend/app/agents/health_advisor/state.py`
- Create: `ai-health-manager-backend/app/agents/health_advisor/prompts.py`
- Create: `ai-health-manager-backend/app/agents/health_advisor/nodes.py`

- [ ] **Step 1: Create state.py**

`app/agents/health_advisor/__init__.py`: empty file

`app/agents/health_advisor/state.py`:
```python
from typing import TypedDict


class HealthAdvisorState(TypedDict, total=False):
    # Input
    user_message: str
    attachments: list[dict]
    session_id: str
    user_id: str

    # Context
    user_profile: dict
    chat_history: list[dict]
    relevant_memories: list[dict]
    rag_context: list[dict]

    # Intermediate
    intent: str
    safety_flag: str | None
    sub_intents: list[str]
    sub_agent_tasks: list[dict]
    sub_agent_results: list[dict]

    # Output
    response: str
    citations: list[dict]
    suggested_questions: list[str]
```

- [ ] **Step 2: Create prompts.py**

`app/agents/health_advisor/prompts.py`:
```python
INTENT_CLASSIFY_PROMPT = """你是一个健康意图分类器。请分析用户消息,返回JSON。

用户画像摘要: {profile_summary}
对话历史: {chat_history}
用户消息: {user_message}

返回格式:
{{
  "intent": "general_health | nutrition | environment | exercise | multi_domain",
  "safety_flag": "urgent | null",
  "sub_intents": [],
  "reasoning": "分类理由"
}}

安全规则:
- 用户描述胸痛、呼吸困难、意识模糊、大量出血、剧烈头痛、疑似中风(口歪眼斜/肢体无力)等症状时,safety_flag必须为"urgent"
- 一般健康咨询(饮食、运动、睡眠等)为general_health
- 涉及食物分析、营养计算为nutrition
- 涉及空气质量、天气、环境为environment
- 涉及运动建议、训练计划为exercise
- 同时涉及多个领域为multi_domain,并在sub_intents中列出"""

URGENT_REPLY_TEMPLATE = """⚠️ 您描述的症状可能需要紧急医疗关注。

建议您:
1. 立即拨打120急救电话或前往最近的医院急诊
2. 在等待救援期间保持冷静,避免剧烈活动
3. 如有同伴,请告知他们您的情况

⚠️ AI健康管家无法替代专业医疗诊断,紧急情况请务必就医。"""

GENERATE_REPLY_PROMPT = """你是AI健康管家,一个专业、温暖的健康顾问。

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
}}"""

PROFILE_EXTRACT_PROMPT = """你是一个健康信息提取助手。请从以下对话中提取用户的健康相关信息。

当前用户画像:
{current_profile}

本轮对话:
用户: {user_message}
助手: {assistant_message}

请提取新增或变更的信息,以JSON格式返回:
{{
  "extracted_fields": {{
    "basic_info": {{}},
    "health_status": {{}},
    "lifestyle": {{}},
    "health_goals": [],
    "diet_preferences": {{}}
  }},
  "confidence": 0.0,
  "source_text": ""
}}

注意:
- 只提取用户明确表达的信息,不要推测
- 如果没有新信息,返回空的extracted_fields(所有子字段为空dict或空list)
- confidence为0-1之间的浮点数
- 数组字段中,新增项用"+"前缀,移除项用"-"前缀"""

DISCLAIMER = "\n\n💡 以上建议仅供参考,不能替代专业医疗诊断。如有疑问请咨询医生。"
```

- [ ] **Step 3: Create nodes.py**

`app/agents/health_advisor/nodes.py`:
```python
import logging
from concurrent.futures import ThreadPoolExecutor

from app.agents.health_advisor.state import HealthAdvisorState
from app.agents.health_advisor.prompts import (
    INTENT_CLASSIFY_PROMPT,
    URGENT_REPLY_TEMPLATE,
    GENERATE_REPLY_PROMPT,
    PROFILE_EXTRACT_PROMPT,
    DISCLAIMER,
)
from app.llm.deepseek import deepseek_client
from app.memory.short_term import short_term_memory
from app.memory.profile import profile_manager
from app.rag.retriever import rag_retriever
from app.agents.orchestrator import orchestrator

logger = logging.getLogger(__name__)
_executor = ThreadPoolExecutor(max_workers=2)


def _format_profile(profile: dict) -> str:
    if not profile:
        return "暂无用户画像"
    parts = []
    bi = profile.get("basic_info", {})
    if bi:
        parts.append(f"基本信息: {bi}")
    hs = profile.get("health_status", {})
    if hs:
        parts.append(f"健康状况: {hs}")
    ls = profile.get("lifestyle", {})
    if ls:
        parts.append(f"生活习惯: {ls}")
    hg = profile.get("health_goals", [])
    if hg:
        parts.append(f"健康目标: {hg}")
    dp = profile.get("diet_preferences", {})
    if dp:
        parts.append(f"饮食偏好: {dp}")
    return "\n".join(parts) if parts else "暂无用户画像"


def _format_history(history: list[dict]) -> str:
    if not history:
        return "无历史对话"
    lines = []
    for msg in history[-10:]:
        role = "用户" if msg["role"] == "user" else "助手"
        lines.append(f"{role}: {msg['content'][:200]}")
    return "\n".join(lines)


async def load_context_node(state: HealthAdvisorState) -> dict:
    """Load user profile and chat history."""
    chat_history = short_term_memory.get_history(state["session_id"])
    # In MVP, relevant_memories is empty (no vector search)
    return {
        "chat_history": chat_history,
        "relevant_memories": [],
    }


async def classify_intent_node(state: HealthAdvisorState) -> dict:
    """Classify user intent and check for safety flags."""
    profile_summary = _format_profile(state.get("user_profile", {}))
    history_text = _format_history(state.get("chat_history", []))

    prompt = INTENT_CLASSIFY_PROMPT.format(
        profile_summary=profile_summary,
        chat_history=history_text,
        user_message=state["user_message"],
    )
    result = await deepseek_client.json_chat(prompt, state["user_message"])

    intent = result.get("intent", "general_health")
    safety_flag = result.get("safety_flag")
    if safety_flag == "null" or safety_flag is None:
        safety_flag = None
    sub_intents = result.get("sub_intents", [])

    return {
        "intent": intent,
        "safety_flag": safety_flag,
        "sub_intents": sub_intents,
    }


async def urgent_reply_node(state: HealthAdvisorState) -> dict:
    """Return urgent medical advice."""
    return {
        "response": URGENT_REPLY_TEMPLATE,
        "citations": [],
        "suggested_questions": [
            "附近有哪些医院急诊？",
            "等待救援时应该注意什么？",
            "如何判断是否需要叫救护车？",
        ],
    }


async def rag_retrieve_node(state: HealthAdvisorState) -> dict:
    """Retrieve relevant knowledge from local RAG."""
    results = rag_retriever.search(state["user_message"], top_k=5)
    rag_context = [
        {"text": r["text"], "source": r["source"], "score": r["score"]}
        for r in results
    ]
    return {"rag_context": rag_context}


async def dispatch_node(state: HealthAdvisorState) -> dict:
    """Dispatch to sub-agents via orchestrator. MVP: returns empty results."""
    intent = state.get("intent", "")
    sub_intents = state.get("sub_intents", [])

    intent_to_agent = {
        "nutrition": "nutrition",
        "environment": "environment",
        "exercise": "exercise",
    }

    tasks = []
    if intent in intent_to_agent:
        tasks.append({
            "agent": intent_to_agent[intent],
            "payload": {
                "user_message": state["user_message"],
                "attachments": state.get("attachments", []),
                "user_profile": state.get("user_profile", {}),
            },
        })
    for si in sub_intents:
        if si in intent_to_agent and si != intent:
            tasks.append({
                "agent": intent_to_agent[si],
                "payload": {
                    "user_message": state["user_message"],
                    "user_profile": state.get("user_profile", {}),
                },
            })

    results = await orchestrator.dispatch(tasks)
    return {"sub_agent_results": results}


async def aggregate_node(state: HealthAdvisorState) -> dict:
    """Aggregate sub-agent results. MVP: pass through."""
    return {}


async def generate_reply_node(state: HealthAdvisorState) -> dict:
    """Generate final reply using LLM."""
    profile_summary = _format_profile(state.get("user_profile", {}))
    history_text = _format_history(state.get("chat_history", []))

    rag_text = "无知识库参考"
    rag_ctx = state.get("rag_context", [])
    if rag_ctx:
        parts = [f"[来源: {r['source']}]\n{r['text']}" for r in rag_ctx]
        rag_text = "\n\n".join(parts)

    sub_results_text = "无子Agent结果"
    sub_results = state.get("sub_agent_results", [])
    if sub_results:
        parts = [str(r) for r in sub_results if r.get("status") == "success"]
        if parts:
            sub_results_text = "\n\n".join(parts)

    memories_text = "无相关记忆"
    memories = state.get("relevant_memories", [])
    if memories:
        memories_text = "\n".join([m.get("content", "") for m in memories])

    prompt = GENERATE_REPLY_PROMPT.format(
        user_profile_summary=profile_summary,
        relevant_memories=memories_text,
        rag_context=rag_text,
        sub_agent_results=sub_results_text,
        chat_history=history_text,
        user_message=state["user_message"],
    )

    result = await deepseek_client.json_chat(prompt, state["user_message"])

    response = result.get("response", result.get("raw_response", "抱歉,我暂时无法回答这个问题。"))
    citations = result.get("citations", [])
    suggested = result.get("suggested_questions", [
        "还有什么想了解的吗？",
        "需要更详细的建议吗？",
        "有其他健康问题吗？",
    ])

    return {
        "response": response,
        "citations": citations,
        "suggested_questions": suggested,
    }


async def post_process_node(state: HealthAdvisorState) -> dict:
    """Add disclaimer and trigger async profile extraction."""
    response = state.get("response", "")

    # Add disclaimer if not urgent (urgent already has its own)
    if state.get("safety_flag") != "urgent" and DISCLAIMER not in response:
        response += DISCLAIMER

    # Async profile extraction (fire and forget in MVP)
    # This will be called from the chat endpoint after saving the message

    return {"response": response}
```

- [ ] **Step 4: Commit**

```bash
git add app/agents/health_advisor/
git commit -m "feat: health advisor agent state, prompts, and node implementations"
```

---

### Task 9: Health Advisor Agent — LangGraph Graph Assembly

**Files:**
- Create: `ai-health-manager-backend/app/agents/health_advisor/graph.py`
- Create: `ai-health-manager-backend/tests/test_agents.py`

- [ ] **Step 1: Create graph.py**

`app/agents/health_advisor/graph.py`:
```python
from langgraph.graph import StateGraph, END

from app.agents.base import BaseAgent
from app.agents.health_advisor.state import HealthAdvisorState
from app.agents.health_advisor.nodes import (
    load_context_node,
    classify_intent_node,
    urgent_reply_node,
    rag_retrieve_node,
    dispatch_node,
    aggregate_node,
    generate_reply_node,
    post_process_node,
)


def safety_router(state: HealthAdvisorState) -> str:
    if state.get("safety_flag") == "urgent":
        return "urgent"
    intent = state.get("intent", "general_health")
    if intent in ("nutrition", "environment", "exercise", "multi_domain"):
        return "need_sub_agents"
    return "normal"


def build_health_advisor_graph():
    graph = StateGraph(HealthAdvisorState)

    graph.add_node("load_context", load_context_node)
    graph.add_node("classify_intent", classify_intent_node)
    graph.add_node("urgent_reply", urgent_reply_node)
    graph.add_node("rag_retrieve", rag_retrieve_node)
    graph.add_node("dispatch", dispatch_node)
    graph.add_node("aggregate", aggregate_node)
    graph.add_node("generate_reply", generate_reply_node)
    graph.add_node("post_process", post_process_node)

    graph.set_entry_point("load_context")
    graph.add_edge("load_context", "classify_intent")

    graph.add_conditional_edges(
        "classify_intent",
        safety_router,
        {
            "urgent": "urgent_reply",
            "normal": "rag_retrieve",
            "need_sub_agents": "dispatch",
        },
    )

    graph.add_edge("urgent_reply", "post_process")
    graph.add_edge("rag_retrieve", "generate_reply")
    graph.add_edge("dispatch", "aggregate")
    graph.add_edge("aggregate", "generate_reply")
    graph.add_edge("generate_reply", "post_process")
    graph.add_edge("post_process", END)

    return graph.compile()


class HealthAdvisorAgent(BaseAgent):
    def __init__(self):
        self._graph = build_health_advisor_graph()

    @property
    def name(self) -> str:
        return "health_advisor"

    @property
    def description(self) -> str:
        return "主健康顾问Agent,负责通用健康咨询、上下文管理和对话生成"

    async def invoke(self, payload: dict) -> dict:
        result = await self._graph.ainvoke(payload)
        return {
            "response": result.get("response", ""),
            "citations": result.get("citations", []),
            "suggested_questions": result.get("suggested_questions", []),
            "intent": result.get("intent", ""),
            "safety_flag": result.get("safety_flag"),
        }
```

- [ ] **Step 2: Write tests (mocked LLM)**

`tests/test_agents.py`:
```python
import pytest
from unittest.mock import AsyncMock, patch

from app.agents.health_advisor.graph import HealthAdvisorAgent, safety_router
from app.rag.retriever import rag_retriever


@pytest.fixture(autouse=True)
def index_rag():
    rag_retriever.index()


def test_safety_router_urgent():
    state = {"safety_flag": "urgent", "intent": "general_health"}
    assert safety_router(state) == "urgent"


def test_safety_router_normal():
    state = {"safety_flag": None, "intent": "general_health"}
    assert safety_router(state) == "normal"


def test_safety_router_sub_agents():
    state = {"safety_flag": None, "intent": "nutrition"}
    assert safety_router(state) == "need_sub_agents"


def test_safety_router_multi_domain():
    state = {"safety_flag": None, "intent": "multi_domain"}
    assert safety_router(state) == "need_sub_agents"


@pytest.mark.asyncio
async def test_health_advisor_general_health():
    agent = HealthAdvisorAgent()

    classify_response = {"intent": "general_health", "safety_flag": None, "sub_intents": [], "reasoning": "test"}
    reply_response = {
        "response": "建议您保持良好的作息习惯",
        "citations": [],
        "suggested_questions": ["如何改善睡眠？"],
    }

    async def mock_json_chat(prompt, msg):
        if "意图分类器" in prompt:
            return classify_response
        return reply_response

    with patch("app.agents.health_advisor.nodes.deepseek_client") as mock_client:
        mock_client.json_chat = AsyncMock(side_effect=mock_json_chat)
        result = await agent.invoke({
            "user_message": "最近睡眠不好怎么办",
            "session_id": "test-session",
            "user_id": "test-user",
            "attachments": [],
            "user_profile": {},
        })

    assert "response" in result
    assert isinstance(result["response"], str)
    assert len(result["response"]) > 0


@pytest.mark.asyncio
async def test_health_advisor_urgent():
    agent = HealthAdvisorAgent()

    classify_response = {"intent": "general_health", "safety_flag": "urgent", "sub_intents": [], "reasoning": "chest pain"}

    with patch("app.agents.health_advisor.nodes.deepseek_client") as mock_client:
        mock_client.json_chat = AsyncMock(return_value=classify_response)
        result = await agent.invoke({
            "user_message": "我胸口剧烈疼痛",
            "session_id": "test-session",
            "user_id": "test-user",
            "attachments": [],
            "user_profile": {},
        })

    assert "urgent" in result.get("safety_flag", "") or "120" in result.get("response", "")
```

- [ ] **Step 3: Run tests**

Run: `pytest tests/test_agents.py -v`
Expected: 6 tests PASS

- [ ] **Step 4: Commit**

```bash
git add app/agents/health_advisor/graph.py tests/test_agents.py
git commit -m "feat: health advisor LangGraph state machine with full node wiring"
```

---

### Task 10: Chat API Endpoint & Suggestions Endpoint

**Files:**
- Create: `ai-health-manager-backend/app/schemas/chat.py`
- Create: `ai-health-manager-backend/app/schemas/common.py`
- Create: `ai-health-manager-backend/app/api/v1/chat.py`
- Create: `ai-health-manager-backend/app/api/v1/suggestions.py`
- Modify: `ai-health-manager-backend/app/api/v1/router.py`
- Modify: `ai-health-manager-backend/app/main.py`
- Create: `ai-health-manager-backend/tests/test_chat_api.py`

- [ ] **Step 1: Create schemas/chat.py and schemas/common.py**

`app/schemas/chat.py`:
```python
from pydantic import BaseModel, Field


class LocationContext(BaseModel):
    lat: float | None = None
    lon: float | None = None
    city: str | None = None


class ChatContext(BaseModel):
    location: LocationContext | None = None


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=5000)
    session_id: str | None = None
    context: ChatContext | None = None
    attachments: list[dict] = Field(default_factory=list)


class AgentTrace(BaseModel):
    intent: str = ""
    safety_flag: str | None = None
    agents_called: list[str] = Field(default_factory=list)
    duration_ms: int = 0


class Citation(BaseModel):
    source: str
    content: str


class ChatResponse(BaseModel):
    session_id: str
    response: str
    citations: list[Citation] = Field(default_factory=list)
    suggested_questions: list[str] = Field(default_factory=list)
    agent_trace: AgentTrace = Field(default_factory=AgentTrace)
```

`app/schemas/common.py`:
```python
from pydantic import BaseModel, Field


class SuggestionItem(BaseModel):
    id: str
    question: str
    category: str
    icon: str


class SuggestionsResponse(BaseModel):
    suggestions: list[SuggestionItem] = Field(default_factory=list)
```

- [ ] **Step 2: Create api/v1/chat.py**

`app/api/v1/chat.py`:
```python
import time
import uuid
import logging
from concurrent.futures import ThreadPoolExecutor

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db, get_current_user
from app.models.user import User
from app.models.chat import ChatSession, ChatMessage
from app.schemas.chat import ChatRequest, ChatResponse, AgentTrace, Citation
from app.agents.health_advisor.graph import HealthAdvisorAgent
from app.memory.short_term import short_term_memory
from app.memory.profile import profile_manager
from app.llm.deepseek import deepseek_client
from app.agents.health_advisor.prompts import PROFILE_EXTRACT_PROMPT

logger = logging.getLogger(__name__)
router = APIRouter(tags=["chat"])

_health_advisor = HealthAdvisorAgent()
_executor = ThreadPoolExecutor(max_workers=2)


@router.post("/chat", response_model=ChatResponse)
async def chat(
    req: ChatRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    start_time = time.time()

    # Get or create session
    if req.session_id:
        session_id = req.session_id
    else:
        session = ChatSession(user_id=user.id)
        db.add(session)
        await db.flush()
        session_id = session.id

    # Load user profile
    user_profile = await profile_manager.load_profile(db, user.id)

    # Add user message to short-term memory
    short_term_memory.add_message(session_id, "user", req.message)

    # Invoke health advisor agent
    result = await _health_advisor.invoke({
        "user_message": req.message,
        "session_id": session_id,
        "user_id": user.id,
        "attachments": req.attachments,
        "user_profile": user_profile,
    })

    response_text = result.get("response", "抱歉,我暂时无法回答这个问题。")
    citations = result.get("citations", [])
    suggested = result.get("suggested_questions", [])

    # Add assistant message to short-term memory
    short_term_memory.add_message(session_id, "assistant", response_text)

    # Save messages to database
    user_msg = ChatMessage(
        session_id=session_id,
        role="user",
        content=req.message,
        attachments=req.attachments,
    )
    assistant_msg = ChatMessage(
        session_id=session_id,
        role="assistant",
        content=response_text,
        citations=citations,
        suggested_questions=suggested,
    )
    db.add(user_msg)
    db.add(assistant_msg)
    await db.commit()

    # Async profile extraction (fire and forget)
    _trigger_profile_extraction(db, user.id, user_profile, req.message, response_text)

    duration_ms = int((time.time() - start_time) * 1000)

    return ChatResponse(
        session_id=session_id,
        response=response_text,
        citations=[Citation(**c) for c in citations if isinstance(c, dict) and "source" in c],
        suggested_questions=suggested[:3],
        agent_trace=AgentTrace(
            intent=result.get("intent", ""),
            safety_flag=result.get("safety_flag"),
            agents_called=[],
            duration_ms=duration_ms,
        ),
    )


def _trigger_profile_extraction(db, user_id, current_profile, user_message, assistant_message):
    """Fire-and-forget profile extraction. Errors are logged, not raised."""
    import asyncio

    async def _extract():
        try:
            prompt = PROFILE_EXTRACT_PROMPT.format(
                current_profile=str(current_profile),
                user_message=user_message,
                assistant_message=assistant_message,
            )
            result = await deepseek_client.json_chat(prompt, user_message)
            extracted = result.get("extracted_fields", {})
            confidence = result.get("confidence", 0)
            if confidence >= 0.7 and any(v for v in extracted.values() if v):
                from app.models.database import async_session
                async with async_session() as session:
                    await profile_manager.update_profile(session, user_id, extracted)
                    logger.info("Profile updated for user %s (confidence: %.2f)", user_id, confidence)
        except Exception as e:
            logger.warning("Profile extraction failed: %s", e)

    try:
        loop = asyncio.get_event_loop()
        loop.create_task(_extract())
    except RuntimeError:
        pass
```

- [ ] **Step 3: Create api/v1/suggestions.py**

`app/api/v1/suggestions.py`:
```python
import uuid

from fastapi import APIRouter, Depends, Query

from app.api.deps import get_current_user
from app.models.user import User
from app.schemas.common import SuggestionItem, SuggestionsResponse

router = APIRouter(tags=["suggestions"])

DEFAULT_SUGGESTIONS = {
    "chat": [
        SuggestionItem(id=str(uuid.uuid4()), question="分析我的饮食营养", category="nutrition", icon="🍎"),
        SuggestionItem(id=str(uuid.uuid4()), question="今天适合户外运动吗？", category="environment", icon="🌤️"),
        SuggestionItem(id=str(uuid.uuid4()), question="如何改善睡眠质量？", category="health", icon="😴"),
        SuggestionItem(id=str(uuid.uuid4()), question="推荐一个运动计划", category="exercise", icon="🏃"),
        SuggestionItem(id=str(uuid.uuid4()), question="高血压饮食注意事项", category="health", icon="❤️"),
    ],
    "health": [
        SuggestionItem(id=str(uuid.uuid4()), question="我的健康数据趋势如何？", category="health", icon="📊"),
        SuggestionItem(id=str(uuid.uuid4()), question="如何降低血压？", category="health", icon="❤️"),
        SuggestionItem(id=str(uuid.uuid4()), question="每天应该喝多少水？", category="health", icon="💧"),
    ],
    "nutrition": [
        SuggestionItem(id=str(uuid.uuid4()), question="今天午餐吃什么健康？", category="nutrition", icon="🥗"),
        SuggestionItem(id=str(uuid.uuid4()), question="减脂期间怎么吃？", category="nutrition", icon="🍎"),
    ],
}


@router.get("/suggestions", response_model=SuggestionsResponse)
async def get_suggestions(
    context: str = Query(default="chat", regex="^(chat|health|nutrition)$"),
    count: int = Query(default=5, ge=1, le=10),
    user: User = Depends(get_current_user),
):
    suggestions = DEFAULT_SUGGESTIONS.get(context, DEFAULT_SUGGESTIONS["chat"])
    return SuggestionsResponse(suggestions=suggestions[:count])
```

- [ ] **Step 4: Update router.py to include chat and suggestions**

`app/api/v1/router.py` (replace entire content):
```python
from fastapi import APIRouter

from app.api.v1.auth_routes import router as auth_router
from app.api.v1.chat import router as chat_router
from app.api.v1.suggestions import router as suggestions_router

v1_router = APIRouter(prefix="/api/v1")
v1_router.include_router(auth_router)
v1_router.include_router(chat_router)
v1_router.include_router(suggestions_router)
```

- [ ] **Step 5: Update main.py to init RAG index on startup**

Add RAG index initialization to the lifespan in `app/main.py`:

```python
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.router import v1_router
from app.models.database import init_db
from app.rag.retriever import rag_retriever


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    rag_retriever.index()
    yield


app = FastAPI(title="AI健康管家", version="0.1.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(v1_router)
```

- [ ] **Step 6: Write integration tests (mocked LLM)**

`tests/test_chat_api.py`:
```python
import pytest
from unittest.mock import AsyncMock, patch
from httpx import AsyncClient, ASGITransport

from app.main import app
from app.models.database import Base, engine


@pytest.fixture(autouse=True)
async def setup_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest.fixture
async def client():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as c:
        yield c


@pytest.fixture
async def auth_token(client):
    resp = await client.post("/api/v1/auth/register", json={"username": "chatuser", "password": "secret123"})
    return resp.json()["token"]


@pytest.mark.asyncio
async def test_chat_endpoint(client, auth_token):
    classify_response = {"intent": "general_health", "safety_flag": None, "sub_intents": [], "reasoning": "test"}
    reply_response = {
        "response": "建议您每天保持7-8小时睡眠",
        "citations": [{"source": "WHO睡眠指南", "content": "成人建议7-9小时"}],
        "suggested_questions": ["如何改善深度睡眠？", "睡前应该避免什么？", "午睡多久合适？"],
    }
    extract_response = {"extracted_fields": {}, "confidence": 0.3, "source_text": ""}

    call_count = 0

    async def mock_json_chat(prompt, msg):
        nonlocal call_count
        call_count += 1
        if "意图分类器" in prompt:
            return classify_response
        if "健康信息提取" in prompt:
            return extract_response
        return reply_response

    with patch("app.agents.health_advisor.nodes.deepseek_client") as mock_nodes, \
         patch("app.api.v1.chat.deepseek_client") as mock_chat:
        mock_nodes.json_chat = AsyncMock(side_effect=mock_json_chat)
        mock_chat.json_chat = AsyncMock(side_effect=mock_json_chat)

        resp = await client.post(
            "/api/v1/chat",
            json={"message": "最近睡眠不好怎么办？"},
            headers={"Authorization": f"Bearer {auth_token}"},
        )

    assert resp.status_code == 200
    data = resp.json()
    assert "session_id" in data
    assert len(data["response"]) > 0
    assert "suggested_questions" in data
    assert "agent_trace" in data


@pytest.mark.asyncio
async def test_chat_requires_auth(client):
    resp = await client.post("/api/v1/chat", json={"message": "hello"})
    assert resp.status_code == 403 or resp.status_code == 401


@pytest.mark.asyncio
async def test_suggestions_endpoint(client, auth_token):
    resp = await client.get(
        "/api/v1/suggestions",
        headers={"Authorization": f"Bearer {auth_token}"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert "suggestions" in data
    assert len(data["suggestions"]) > 0
    assert "question" in data["suggestions"][0]


@pytest.mark.asyncio
async def test_suggestions_with_context(client, auth_token):
    resp = await client.get(
        "/api/v1/suggestions?context=nutrition&count=2",
        headers={"Authorization": f"Bearer {auth_token}"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert len(data["suggestions"]) <= 2
```

- [ ] **Step 7: Run all tests**

Run: `pytest tests/ -v`
Expected: All tests PASS

- [ ] **Step 8: Commit**

```bash
git add app/schemas/ app/api/v1/ app/main.py tests/test_chat_api.py
git commit -m "feat: chat and suggestions API endpoints with full agent integration"
```

---

### Task 11: Final Wiring — README, .env.example, Smoke Test

**Files:**
- Create: `ai-health-manager-backend/README.md`
- Verify: `ai-health-manager-backend/.env.example`

- [ ] **Step 1: Create README.md**

`ai-health-manager-backend/README.md`:
```markdown
# AI健康管家 - 后端MVP

多模态智能健康管理Agent系统后端服务。

## 技术栈

- FastAPI + Uvicorn
- LangChain + LangGraph (Health Advisor Agent)
- SQLite + SQLAlchemy (数据存储)
- DeepSeek V3 API (LLM)
- jieba + scikit-learn (本地RAG检索)

## 快速开始

### 1. 安装依赖

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. 配置环境变量

```bash
cp .env.example .env
# 编辑 .env，填入 DEEPSEEK_API_KEY
```

### 3. 启动服务

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 4. 访问API文档

打开 http://localhost:8000/docs

## API接口

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | /api/v1/auth/register | 用户注册 |
| POST | /api/v1/auth/login | 用户登录 |
| POST | /api/v1/chat | 发送消息 |
| GET | /api/v1/suggestions | 获取推荐问题 |

## 运行测试

```bash
pytest tests/ -v
```
```

- [ ] **Step 2: Run full test suite**

Run: `pytest tests/ -v --tb=short`
Expected: All tests PASS (config: 2, models: 3, auth: 4, llm: 4, memory: 8, rag: 5, agents: 6, chat_api: 4 = ~36 tests)

- [ ] **Step 3: Commit**

```bash
git add README.md
git commit -m "docs: add README with setup instructions and API reference"
```

- [ ] **Step 4: Manual smoke test (optional, requires DEEPSEEK_API_KEY)**

```bash
# Terminal 1: Start server
cp .env.example .env
# Edit .env with real DEEPSEEK_API_KEY
uvicorn app.main:app --reload --port 8000

# Terminal 2: Test
# Register
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"username":"test","password":"test123"}'

# Chat (use token from register response)
curl -X POST http://localhost:8000/api/v1/chat \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <TOKEN>" \
  -d '{"message":"最近睡眠不好，有什么建议吗？"}'

# Suggestions
curl -X GET "http://localhost:8000/api/v1/suggestions" \
  -H "Authorization: Bearer <TOKEN>"
```

- [ ] **Step 5: Final commit with all files**

```bash
git add -A
git commit -m "feat: AI健康管家后端MVP complete - health advisor agent with chat API"
```
