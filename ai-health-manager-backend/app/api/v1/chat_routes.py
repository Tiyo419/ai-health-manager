"""Chat API routes."""

import json
import logging
import uuid
from typing import AsyncGenerator

from fastapi import APIRouter, Form, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from app.agents.health_advisor import HealthAdvisorAgent, HealthAdvisorState

logger = logging.getLogger(__name__)

router = APIRouter()

# In-memory session store (use Redis in production)
sessions = {}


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
):
    """Send a message and get a response."""
    try:
        # Get or create session
        if not session_id or session_id not in sessions:
            session_id = str(uuid.uuid4())
            sessions[session_id] = {
                "id": session_id,
                "messages": [],
            }

        # Create agent
        agent = HealthAdvisorAgent()

        # Create state
        state = HealthAdvisorState(
            user_message=message,
            user_id="anonymous",
            session_id=session_id,
        )

        # Process through agent
        result = await agent.process(state)

        # Store message in session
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

    except Exception as e:
        logger.error(f"Error in send_message: {e}")
        raise HTTPException(status_code=500, detail=str(e))


async def stream_response(
    message: str,
    session_id: str | None,
) -> AsyncGenerator[str, None]:
    """Stream response using SSE."""
    try:
        # Get or create session
        if not session_id or session_id not in sessions:
            session_id = str(uuid.uuid4())
            sessions[session_id] = {
                "id": session_id,
                "messages": [],
            }

        # Create agent
        agent = HealthAdvisorAgent()

        # Create state
        state = HealthAdvisorState(
            user_message=message,
            user_id="anonymous",
            session_id=session_id,
        )

        # Process through agent
        result = await agent.process(state)

        # Stream the response word by word
        response = result.get("response", "")
        words = response.split(" ")

        for i, word in enumerate(words):
            chunk = word + (" " if i < len(words) - 1 else "")
            data = json.dumps({"content": chunk}, ensure_ascii=False)
            yield f"data: {data}\n\n"

        # Send citations
        citations = result.get("citations", [])
        if citations:
            data = json.dumps({"citations": citations}, ensure_ascii=False)
            yield f"data: {data}\n\n"

        # Send suggested questions
        suggested_questions = result.get("suggested_questions", [])
        if suggested_questions:
            data = json.dumps({"suggestedQuestions": suggested_questions}, ensure_ascii=False)
            yield f"data: {data}\n\n"

        # Send done signal
        yield f"data: {json.dumps({'done': True})}\n\n"

    except Exception as e:
        logger.error(f"Error in stream_response: {e}")
        error_data = json.dumps({"error": str(e)})
        yield f"data: {error_data}\n\n"


@router.post("/stream")
async def send_message_stream(
    message: str = Form(...),
    session_id: str | None = Form(None),
):
    """Send a message and get a streaming response using SSE."""
    return StreamingResponse(
        stream_response(message, session_id),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )


@router.get("/history")
async def get_chat_history(session_id: str):
    """Get chat history for a session."""
    if session_id not in sessions:
        return {"messages": []}
    return {"messages": sessions[session_id].get("messages", [])}


@router.post("/session")
async def create_session():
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
            "🍎 分析我的饮食",
            "🏃 今日运动建议",
            "😴 改善睡眠质量",
            "🌤️ 空气质量查询",
        ]
    }
