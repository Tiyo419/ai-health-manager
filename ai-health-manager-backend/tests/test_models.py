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
