"""Chat API endpoints.

This module provides:
- Unified chat interface with multi-agent support
- Intent-based agent routing
- Session management
- Streaming responses
"""

import json
import logging
import re
import uuid
from collections import OrderedDict
from typing import AsyncGenerator

from fastapi import APIRouter, Depends, Form, HTTPException, UploadFile, File
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from app.agents.health_advisor import HealthAdvisorAgent, HealthAdvisorState
from app.agents.nutrition import NutritionAgent, NutritionState
from app.agents.environment import EnvironmentAgent, EnvironmentState
from app.agents.exercise import ExerciseAgent, ExerciseState
from app.agents.orchestrator import orchestrator
from app.agents.registry import agent_registry
from app.api.deps import get_current_user
from app.models.user import User

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/chat", tags=["chat"])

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


class SendMessageRequest(BaseModel):
    """Request model for sending a message."""
    message: str
    session_id: str | None = None


class SendMessageResponse(BaseModel):
    """Response model for sending a message."""
    reply: str
    citations: list[dict] = []
    suggested_questions: list[str] = []
    safety_flag: dict | None = None
    intent: str | None = None


def detect_intent(message: str) -> list[str]:
    """Detect user intent and return list of relevant agent names.

    Args:
        message: User message

    Returns:
        List of agent names to invoke
    """
    msg_lower = message.lower()

    nutrition_keywords = [
        "营养", "饮食", "食物", "热量", "卡路里", "蛋白质", "脂肪", "碳水",
        "减肥", "减脂", "增肌", "食谱", "膳食", "吃饭", "早餐", "午餐", "晚餐",
        "水果", "蔬菜", "肉类", "主食", "零食", "饮料", "牛奶", "鸡蛋",
    ]

    environment_keywords = [
        "天气", "空气", "污染", "pm2.5", "aqi", "温度", "气温",
        "湿度", "紫外线", "uv", "雾霾", "沙尘", "下雨", "下雪",
        "户外运动", "室内运动", "戴口罩", "空气质量", "天气预报",
        "北京", "上海", "广州", "深圳", "杭州", "成都", "西安",
    ]

    exercise_keywords = [
        "运动", "锻炼", "健身", "跑步", "走路", "步数", "有氧",
        "无氧", "力量", "增肌", "减脂", "减肥", "出汗", "心率",
        "热身", "拉伸", "放松", "瑜伽", "普拉提", "HIIT",
        "体能", "耐力", "肌肉", "关节", "膝盖", "腰部",
        "教练", "课程", "健身房", "居家", "户外", "训练计划",
    ]

    agents = []

    if any(kw in msg_lower for kw in nutrition_keywords):
        agents.append("nutrition")

    if any(kw in msg_lower for kw in environment_keywords):
        agents.append("environment")

    if any(kw in msg_lower for kw in exercise_keywords):
        agents.append("exercise")

    if not agents:
        agents.append("health_advisor")

    logger.info(f"[detect_intent] Message: '{message[:50]}...' -> Agents: {agents}")

    return agents


@router.post("/send", response_model=SendMessageResponse)
async def send_message(
    message: str = Form(...),
    session_id: str | None = Form(None),
    current_user: User = Depends(get_current_user),
):
    """Send a message and get a response with multi-agent support.

    This endpoint automatically detects user intent and routes to appropriate agents:
    - Nutrition keywords -> NutritionAgent
    - Environment keywords -> EnvironmentAgent
    - Exercise keywords -> ExerciseAgent
    - General health -> HealthAdvisorAgent
    """
    if len(message) > MAX_MESSAGE_LENGTH:
        raise HTTPException(status_code=400, detail="Message too long")

    try:
        if not session_id or session_id not in sessions:
            session_id = str(uuid.uuid4())
            sessions[session_id] = {
                "id": session_id,
                "messages": [],
                "created_at": str(uuid.uuid4()),
            }

        agent_names = detect_intent(message)

        if len(agent_names) == 1 and agent_names[0] == "health_advisor":
            agent = HealthAdvisorAgent()
            state = HealthAdvisorState(
                user_message=message,
                user_id=current_user.id,
                session_id=session_id,
            )
            result = await agent.process(state)

            response_text = result.get("response", "")
            citations = result.get("citations", [])
            suggested_questions = result.get("suggested_questions", [])
            intent = result.get("intent")

        else:
            tasks = []
            for agent_name in agent_names:
                if agent_name in ["nutrition", "environment", "exercise"]:
                    tasks.append({
                        "agent": agent_name,
                        "payload": {"message": message},
                    })

            if tasks:
                orchestrator_result = await orchestrator.dispatch(
                    tasks=tasks,
                    user_profile={"user_id": current_user.id},
                )

                responses = []
                citations = []
                suggested_questions = []

                for agent_name, result in orchestrator_result.get("completed", {}).items():
                    if isinstance(result, dict):
                        response_text = result.get("response", "")
                        if response_text:
                            responses.append(f"【{agent_name.capitalize()}】\n{response_text}")
                        citations.extend(result.get("citations", []))
                        suggested_questions.extend(result.get("suggested_questions", []))

                response_text = "\n\n".join(responses) if responses else "正在为您分析，请稍候..."
                intent = "multi_agent"

            else:
                agent = HealthAdvisorAgent()
                state = HealthAdvisorState(
                    user_message=message,
                    user_id=current_user.id,
                    session_id=session_id,
                )
                result = await agent.process(state)

                response_text = result.get("response", "")
                citations = result.get("citations", [])
                suggested_questions = result.get("suggested_questions", [])
                intent = result.get("intent")

        sessions[session_id]["messages"].append({
            "role": "user",
            "content": message,
        })
        sessions[session_id]["messages"].append({
            "role": "assistant",
            "content": response_text,
        })

        return SendMessageResponse(
            reply=response_text,
            citations=citations,
            suggested_questions=suggested_questions,
            safety_flag=None,
            intent=intent,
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
        "created_at": json.dumps({}),
    }
    return {"id": session_id, "created_at": json.dumps({})}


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
