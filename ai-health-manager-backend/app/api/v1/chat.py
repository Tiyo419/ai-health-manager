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

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/chat", tags=["chat"])

# Store sessions in memory (use Redis in production)
sessions = {}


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

    # Define keyword patterns for each agent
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

    # Check for matching keywords
    agents = []

    if any(kw in msg_lower for kw in nutrition_keywords):
        agents.append("nutrition")

    if any(kw in msg_lower for kw in environment_keywords):
        agents.append("environment")

    if any(kw in msg_lower for kw in exercise_keywords):
        agents.append("exercise")

    # If no specific agents matched, use health_advisor as default
    if not agents:
        agents.append("health_advisor")

    logger.info(f"[detect_intent] Message: '{message[:50]}...' -> Agents: {agents}")

    return agents


@router.post("/send", response_model=SendMessageResponse)
async def send_message(
    message: str = Form(...),
    session_id: str | None = Form(None),
):
    """Send a message and get a response with multi-agent support.

    This endpoint automatically detects user intent and routes to appropriate agents:
    - Nutrition keywords -> NutritionAgent
    - Environment keywords -> EnvironmentAgent
    - Exercise keywords -> ExerciseAgent
    - General health -> HealthAdvisorAgent
    """
    try:
        # Get or create session
        if not session_id or session_id not in sessions:
            session_id = str(uuid.uuid4())
            sessions[session_id] = {
                "id": session_id,
                "messages": [],
                "created_at": str(uuid.uuid4()),
            }

        # Detect intent and get relevant agents
        agent_names = detect_intent(message)

        # Process with detected agents
        if len(agent_names) == 1 and agent_names[0] == "health_advisor":
            # Use HealthAdvisorAgent for general health queries
            from app.agents.health_advisor import HealthAdvisorAgent, HealthAdvisorState

            agent = HealthAdvisorAgent()
            state = HealthAdvisorState(
                user_message=message,
                user_id="anonymous",
                session_id=session_id,
            )
            result = await agent.process(state)

            response_text = result.get("response", "")
            citations = result.get("citations", [])
            suggested_questions = result.get("suggested_questions", [])
            intent = result.get("intent")

        else:
            # Use multiple specialized agents
            tasks = []
            for agent_name in agent_names:
                if agent_name in ["nutrition", "environment", "exercise"]:
                    tasks.append({
                        "agent": agent_name,
                        "payload": {"message": message},
                    })

            if tasks:
                # Dispatch to multiple agents
                orchestrator_result = await orchestrator.dispatch(
                    tasks=tasks,
                    user_profile={"user_id": "anonymous"},
                )

                # Merge responses from multiple agents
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
                # Fallback to health advisor
                from app.agents.health_advisor import HealthAdvisorAgent, HealthAdvisorState

                agent = HealthAdvisorAgent()
                state = HealthAdvisorState(
                    user_message=message,
                    user_id="anonymous",
                    session_id=session_id,
                )
                result = await agent.process(state)

                response_text = result.get("response", "")
                citations = result.get("citations", [])
                suggested_questions = result.get("suggested_questions", [])
                intent = result.get("intent")

        # Store message in session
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
        "created_at": json.dumps({}),
    }
    return {"id": session_id, "created_at": json.dumps({})}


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
