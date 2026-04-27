from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase

from app.config import settings

engine = create_async_engine(settings.database_url, echo=False)#echo=False — 不要在控制台打印每条 SQL(调试时可以改 True 看 SQL 语句)
async_session = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
#每次要操作数据库,就用这个工厂造一个 session(连接)。

class Base(DeclarativeBase):
    pass


async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def get_session() -> AsyncSession:
    async with async_session() as session:
        yield session
