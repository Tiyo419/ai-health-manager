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
        messages = result.scalars().all()#把结果转成 ChatMessage 对象列表
        return [
            {"role": m.role, "content": m.content, "created_at": str(m.created_at)}
            for m in reversed(messages)
        ]


long_term_memory = LongTermMemory()
