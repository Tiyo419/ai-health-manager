"""State definition for Health Advisor Agent."""

from typing import Any, Optional

from app.agents.base import AgentState


class HealthAdvisorState(AgentState):
    """State schema for Health Advisor Agent.

    Fields:
        user_id: User identifier
        session_id: Session identifier
        user_message: Current user input
        context: Additional context (profile, memories, etc.)

        # Processing state
        intent: Classified intent
        retrieved_docs: RAG retrieved documents
        safety_flag: Safety concern flag

        # Output
        response: Generated response
        citations: Citations for the response
        suggested_questions: Follow-up questions

        # Control
        next_node: Next node to route to
    """

    def __init__(
        self,
        user_id: str = "",
        session_id: str = "",
        user_message: str = "",
        context: Optional[dict] = None,
        **kwargs,
    ):
        super().__init__()
        self["user_id"] = user_id
        self["session_id"] = session_id
        self["user_message"] = user_message
        self["context"] = context or {}

        # Processing state
        self["intent"] = ""
        self["retrieved_docs"] = []
        self["safety_flag"] = None

        # Output
        self["response"] = ""
        self["citations"] = []
        self["suggested_questions"] = []

        # Control
        self["next_node"] = ""

        # Update with any additional kwargs
        self.update(kwargs)

    @property
    def user_id(self) -> str:
        return self.get("user_id", "")

    @property
    def session_id(self) -> str:
        return self.get("session_id", "")

    @property
    def user_message(self) -> str:
        return self.get("user_message", "")

    @property
    def intent(self) -> str:
        return self.get("intent", "")

    @property
    def response(self) -> str:
        return self.get("response", "")
