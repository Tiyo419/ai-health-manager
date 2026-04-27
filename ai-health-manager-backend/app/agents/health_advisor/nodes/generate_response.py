"""Response generation node for Health Advisor Agent."""

import logging

from app.agents.health_advisor.prompts import (
    HEALTH_ADVISOR_PROMPT,
    RESPONSE_GENERATION_PROMPT,
)
from app.agents.health_advisor.state import HealthAdvisorState
from app.llm.deepseek import deepseek_client

logger = logging.getLogger(__name__)


def _build_context_string(state: HealthAdvisorState) -> str:
    """Build context string from state."""
    context_parts = []

    # Add user profile if available
    profile = state.get("context", {}).get("profile", {})
    if profile:
        profile_str = "用户资料："
        if profile.get("basic_info"):
            basic = profile["basic_info"]
            if basic.get("age"):
                profile_str += f"年龄{basic['age']}岁，"
            if basic.get("gender"):
                profile_str += f"性别{basic['gender']}，"
        profile_str += "\n"
        context_parts.append(profile_str)

    # Add retrieved knowledge
    docs = state.get("retrieved_docs", [])
    if docs:
        context_parts.append("\n相关知识：")
        for i, doc in enumerate(docs[:3], 1):
            context_parts.append(f"{i}. {doc['content']}")

    return "\n".join(context_parts)


async def generate_response(state: HealthAdvisorState) -> HealthAdvisorState:
    """Generate response to user query.

    Uses LLM to generate a comprehensive response based on:
    - Retrieved knowledge
    - User profile
    - Conversation history

    Args:
        state: Current state with all necessary information

    Returns:
        Updated state with generated response
    """
    user_message = state.get("user_message", "")
    intent = state.get("intent", "")

    logger.info(f"Generating response for intent: {intent}")

    try:
        # Build context
        context = _build_context_string(state)

        # Build prompt
        prompt = f"""用户问题：{user_message}

{context}

请基于以上信息，提供专业、有用的健康建议。"""

        # Generate response
        response = await deepseek_client.chat(
            system_prompt=HEALTH_ADVISOR_PROMPT,
            user_message=prompt,
        )

        logger.info(f"Generated response: {response[:100]}...")

        # Update state
        state["response"] = response
        state["next_node"] = "post_process"

    except Exception as e:
        logger.error(f"Response generation failed: {e}")
        # Provide fallback response
        state["response"] = "抱歉，我在处理您的问题时遇到了技术问题。请稍后再试，或者尝试用不同的方式描述您的问题。"
        state["next_node"] = "post_process"

    return state
