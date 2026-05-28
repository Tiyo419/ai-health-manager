"""Chat API routes."""

import json
import logging
import uuid
from collections import OrderedDict
from typing import AsyncGenerator

from fastapi import APIRouter, Depends, Form, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from app.agents.health_advisor import HealthAdvisorAgent, HealthAdvisorState
from app.api.deps import get_current_user
from app.models.user import User

logger = logging.getLogger(__name__)

router = APIRouter()

MAX_MESSAGE_LENGTH = 5000
MAX_SESSIONS = 1000


class BoundedSessionStore(OrderedDict):
    """In-memory session store with a max-size eviction policy."""

    def __init__(self, max_size: int = MAX_SESSIONS):
        super().__init__()
        self.max_size = max_size

    def __setitem__(self, key, value):
        super().__setitem__(key, value)
        while len(self) > self.max_size:
            self.popitem(last=False)


sessions = BoundedSessionStore()


class SendMessageResponse(BaseModel):
    """Response model for sending a message."""
    reply: str
    citations: list[dict] = []
    suggested_questions: list[str] = []
    safety_flag: dict | None = None
    intent: str | None = None


@router.post("/send", response_model=SendMessageResponse)
async def send_message(
    message: str = Form(...),
    session_id: str | None = Form(None),
    current_user: User = Depends(get_current_user),
):
    """Send a message and get a response."""
    if len(message) > MAX_MESSAGE_LENGTH:
        raise HTTPException(status_code=400, detail="Message too long")

    try:
        if not session_id or session_id not in sessions:
            session_id = str(uuid.uuid4())
            sessions[session_id] = {
                "id": session_id,
                "messages": [],
            }

        agent = HealthAdvisorAgent()
        state = HealthAdvisorState(
            user_message=message,
            user_id=current_user.id,
            session_id=session_id,
        )
        result = await agent.process(state)

        sessions[session_id]["messages"].append({
            "role": "user",
            "content": message,
        })
        sessions[session_id]["messages"].append({
            "role": "assistant",
            "content": result.get("response", ""),
        })

        return SendMessageResponse(
            reply=result.get("response", ""),
            citations=result.get("citations", []),
            suggested_questions=result.get("suggested_questions", []),
            safety_flag=result.get("safety_flag"),
            intent=result.get("intent"),
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in send_message: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error")


async def stream_response(
    message: str,
    session_id: str | None,
    user_id: str,
) -> AsyncGenerator[str, None]:
    """Stream response using SSE."""
    try:
        if not session_id or session_id not in sessions:
            session_id = str(uuid.uuid4())
            sessions[session_id] = {
                "id": session_id,
                "messages": [],
            }

        agent = HealthAdvisorAgent()
        state = HealthAdvisorState(
            user_message=message,
            user_id=user_id,
            session_id=session_id,
        )
        result = await agent.process(state)

        response = result.get("response", "")
        words = response.split(" ")

        for i, word in enumerate(words):
            chunk = word + (" " if i < len(words) - 1 else "")
            data = json.dumps({"content": chunk}, ensure_ascii=False)
            yield f"data: {data}\n\n"

        citations = result.get("citations", [])
        if citations:
            data = json.dumps({"citations": citations}, ensure_ascii=False)
            yield f"data: {data}\n\n"

        suggested_questions = result.get("suggested_questions", [])
        if suggested_questions:
            data = json.dumps({"suggestedQuestions": suggested_questions}, ensure_ascii=False)
            yield f"data: {data}\n\n"

        yield f"data: {json.dumps({'done': True})}\n\n"

    except Exception as e:
        logger.error(f"Error in stream_response: {e}", exc_info=True)
        yield f"data: {json.dumps({'error': 'Internal server error'})}\n\n"


@router.post("/stream")
async def send_message_stream(
    message: str = Form(...),
    session_id: str | None = Form(None),
    current_user: User = Depends(get_current_user),
):
    """Send a message and get a streaming response using SSE."""
    if len(message) > MAX_MESSAGE_LENGTH:
        raise HTTPException(status_code=400, detail="Message too long")

    return StreamingResponse(
        stream_response(message, session_id, current_user.id),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )


@router.get("/history")
async def get_chat_history(
    session_id: str,
    current_user: User = Depends(get_current_user),
):
    """Get chat history for a session."""
    if session_id not in sessions:
        return {"messages": []}
    return {"messages": sessions[session_id].get("messages", [])}


@router.post("/session")
async def create_session(
    current_user: User = Depends(get_current_user),
):
    """Create a new chat session."""
    session_id = str(uuid.uuid4())
    sessions[session_id] = {
        "id": session_id,
        "messages": [],
    }
    return {"id": session_id}


@router.get("/suggestions")
async def get_suggested_questions():
    """Get suggested questions for the user."""
    return {
        "suggestions": [
            "分析我的饮食",
            "今日运动建议",
            "改善睡眠质量",
            "空气质量查询",
        ]
    }
