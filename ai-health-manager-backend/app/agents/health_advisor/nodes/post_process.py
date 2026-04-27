"""Post-processing node for Health Advisor Agent."""

import asyncio
import logging
from concurrent.futures import ThreadPoolExecutor

from app.agents.health_advisor.prompts import FOLLOWUP_QUESTIONS_PROMPT
from app.agents.health_advisor.state import HealthAdvisorState
from app.llm.deepseek import deepseek_client
from app.memory.profile import profile_manager
from app.memory.short_term import short_term_memory

logger = logging.getLogger(__name__)

# Thread pool for background tasks
_executor = ThreadPoolExecutor(max_workers=2)


def _extract_profile_from_response(response: str, user_message: str) -> dict:
    """Extract profile updates from conversation.

    MVP: Simple keyword-based extraction.
    Future: Use LLM for structured extraction.
    """
    extracted = {}

    # Simple age extraction
    import re
    age_match = re.search(r'(\d+)[\s]*岁', user_message)
    if age_match:
        if "basic_info" not in extracted:
            extracted["basic_info"] = {}
        extracted["basic_info"]["age"] = int(age_match.group(1))

    # Simple gender extraction
    if "男" in user_message and "男性" in user_message:
        if "basic_info" not in extracted:
            extracted["basic_info"] = {}
        extracted["basic_info"]["gender"] = "male"
    elif "女" in user_message and "女性" in user_message:
        if "basic_info" not in extracted:
            extracted["basic_info"] = {}
        extracted["basic_info"]["gender"] = "female"

    # Simple allergy extraction
    if "过敏" in user_message:
        # Try to extract what they're allergic to
        import re
        allergy_pattern = r'对?([\u4e00-\u9fa5]+)过敏'
        matches = re.findall(allergy_pattern, user_message)
        if matches:
            if "allergies" not in extracted:
                extracted["allergies"] = []
            for match in matches:
                if match not in extracted["allergies"]:
                    extracted["allergies"].append(match)

    return extracted


async def _generate_followup_questions(
    user_message: str,
    response: str,
    profile: dict,
) -> list[str]:
    """Generate follow-up questions.

    Args:
        user_message: Original user message
        response: Generated response
        profile: User profile

    Returns:
        List of follow-up questions
    """
    try:
        prompt = FOLLOWUP_QUESTIONS_PROMPT.format(
            user_message=user_message,
            response=response,
            user_profile=str(profile),
        )

        result = await deepseek_client.json_chat(
            system_prompt="你是一个帮助生成健康咨询后续问题的AI助手。",
            user_message=prompt,
        )

        # Handle different result formats
        questions = []
        if isinstance(result, dict):
            questions = result.get("questions", [])
        elif isinstance(result, list):
            questions = result

        if isinstance(questions, list) and len(questions) > 0:
            return questions[:3]  # Max 3 questions

        # Fallback questions
        return [
            "您还有其他健康方面的问题吗？",
            "您想了解更多关于这方面的信息吗？",
        ]

    except Exception as e:
        logger.error(f"Follow-up question generation failed: {e}")
        return [
            "您还有其他健康方面的问题吗？",
            "您想了解更多关于这方面的信息吗？",
        ]


def _update_memory_background(
    user_id: str,
    session_id: str,
    user_message: str,
    response: str,
    extracted_profile: dict,
):
    """Update memory in background (fire-and-forget).

    This function is designed to run in a thread pool executor.
    It updates short-term memory and extracts profile information.
    """
    try:
        # Update short-term memory
        short_term_memory.add_message(session_id, "user", user_message)
        short_term_memory.add_message(session_id, "assistant", response)

        logger.info(f"Updated short-term memory for session {session_id}")

    except Exception as e:
        logger.error(f"Failed to update memory: {e}")


async def post_process(
    state: HealthAdvisorState,
    db=None,  # Optional db session for background tasks
) -> HealthAdvisorState:
    """Post-process the response.

    Performs:
    1. Generate follow-up questions
    2. Extract profile updates (async, fire-and-forget)
    3. Update memory (async, fire-and-forget)

    Args:
        state: Current state with generated response
        db: Optional database session for background tasks

    Returns:
        Updated state with post-processing results
    """
    user_message = state.get("user_message", "")
    response = state.get("response", "")
    profile = state.get("context", {}).get("profile", {})
    user_id = state.get("user_id", "")
    session_id = state.get("session_id", "")

    logger.info("Post-processing response")

    # 1. Generate follow-up questions
    try:
        suggested_questions = await _generate_followup_questions(
            user_message, response, profile
        )
        state["suggested_questions"] = suggested_questions
        logger.info(f"Generated {len(suggested_questions)} follow-up questions")
    except Exception as e:
        logger.error(f"Failed to generate follow-up questions: {e}")
        state["suggested_questions"] = [
            "您还有其他健康方面的问题吗？",
            "您想了解更多关于这方面的信息吗？",
        ]

    # 2. Extract profile updates (simple keyword-based extraction)
    try:
        extracted_profile = _extract_profile_from_response(response, user_message)
        if extracted_profile:
            logger.info(f"Extracted profile updates: {extracted_profile}")
            # Store in state for potential background update
            state["extracted_profile"] = extracted_profile
    except Exception as e:
        logger.error(f"Profile extraction failed: {e}")

    # 3. Update memory in background (fire-and-forget)
    try:
        import asyncio
        from concurrent.futures import ThreadPoolExecutor

        executor = ThreadPoolExecutor(max_workers=1)
        loop = asyncio.get_event_loop()

        # Run memory update in background
        loop.run_in_executor(
            executor,
            _update_memory_background,
            user_id,
            session_id,
            user_message,
            response,
            state.get("extracted_profile", {}),
        )
        logger.info("Memory update scheduled in background")

    except Exception as e:
        logger.error(f"Failed to schedule memory update: {e}")

    # Mark as complete
    state["next_node"] = "end"

    return state
