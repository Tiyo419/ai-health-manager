"""Load context node for Health Advisor Agent.

Loads user profile, conversation history, and other context.
"""

import logging

from sqlalchemy.ext.asyncio import AsyncSession

from app.agents.health_advisor.state import HealthAdvisorState
from app.memory.profile import profile_manager
from app.memory.short_term import short_term_memory
from app.memory.long_term import long_term_memory

logger = logging.getLogger(__name__)


async def load_context(
    state: HealthAdvisorState,
    db: AsyncSession,
) -> HealthAdvisorState:
    """Load context for the current conversation.

    Loads:
    - User profile from database
    - Recent conversation history (short-term memory)
    - Relevant past conversations (long-term memory)

    Args:
        state: Current state
        db: Database session

    Returns:
        Updated state with loaded context
    """
    user_id = state["user_id"]
    session_id = state["session_id"]

    logger.info(f"Loading context for user {user_id}, session {session_id}")

    # Initialize context
    context = {
        "profile": {},
        "short_term_history": [],
        "long_term_memories": [],
    }

    try:
        # Load user profile
        profile = await profile_manager.load_profile(db, user_id)
        context["profile"] = profile
        logger.debug(f"Loaded profile for user {user_id}")
    except Exception as e:
        logger.warning(f"Failed to load profile for user {user_id}: {e}")

    try:
        # Load short-term memory (recent conversation)
        short_history = short_term_memory.get_history(session_id)
        context["short_term_history"] = short_history
        logger.debug(f"Loaded {len(short_history)} messages from short-term memory")
    except Exception as e:
        logger.warning(f"Failed to load short-term memory: {e}")

    try:
        # Load long-term memory (relevant past conversations)
        long_memories = await long_term_memory.get_recent_messages(
            db, user_id, days=30, limit=20
        )
        context["long_term_memories"] = long_memories
        logger.debug(f"Loaded {len(long_memories)} messages from long-term memory")
    except Exception as e:
        logger.warning(f"Failed to load long-term memory: {e}")

    # Update state with loaded context
    state["context"] = context
    state["next_node"] = "classify_intent"

    return state
