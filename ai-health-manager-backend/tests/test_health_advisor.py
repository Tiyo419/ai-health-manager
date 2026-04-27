"""Tests for Health Advisor Agent."""

import pytest
from unittest.mock import AsyncMock, patch, MagicMock

from app.agents.health_advisor.agent import HealthAdvisorAgent
from app.agents.health_advisor.state import HealthAdvisorState
from app.agents.health_advisor.nodes.check_safety import check_safety
from app.agents.health_advisor.nodes.classify_intent import classify_intent


class TestHealthAdvisorState:
    """Test HealthAdvisorState."""

    def test_state_creation(self):
        """Test state initialization."""
        state = HealthAdvisorState(
            user_id="user123",
            session_id="session456",
            user_message="我今天头疼",
        )

        assert state.user_id == "user123"
        assert state.session_id == "session456"
        assert state.user_message == "我今天头疼"
        assert state.context == {}
        assert state.retrieved_docs == []
        assert state.safety_flag is None

    def test_state_properties(self):
        """Test state properties."""
        state = HealthAdvisorState()
        state["intent"] = "symptom_check"
        state["response"] = "Test response"

        assert state.intent == "symptom_check"
        assert state.response == "Test response"


class TestHealthAdvisorAgent:
    """Test HealthAdvisorAgent."""

    def test_agent_initialization(self):
        """Test agent initialization."""
        agent = HealthAdvisorAgent()

        assert agent.name == "health_advisor"
        assert agent.description == "健康顾问 - 处理一般健康咨询、生活方式建议和健康教育"
        assert agent.version == "1.0.0"

    def test_agent_info(self):
        """Test getting agent info."""
        agent = HealthAdvisorAgent()
        info = agent.get_info()

        assert info["name"] == "health_advisor"
        assert "description" in info
        assert "version" in info

    @pytest.mark.asyncio
    async def test_agent_process(self):
        """Test agent processing."""
        agent = HealthAdvisorAgent()

        # Mock the graph
        mock_graph = AsyncMock()
        mock_graph.ainvoke.return_value = HealthAdvisorState(
            user_id="user123",
            session_id="session456",
            user_message="你好",
            response="你好！我是AI健康管家，有什么可以帮助您的吗？",
        )

        agent._graph = mock_graph

        state = HealthAdvisorState(
            user_id="user123",
            session_id="session456",
            user_message="你好",
        )

        result = await agent.process(state)

        assert result.response == "你好！我是AI健康管家，有什么可以帮助您的吗？"
        mock_graph.ainvoke.assert_called_once()


class TestCheckSafetyNode:
    """Test check_safety node."""

    @pytest.mark.asyncio
    async def test_urgent_keyword_detection(self):
        """Test urgent keyword detection."""
        state = HealthAdvisorState(
            user_id="user123",
            session_id="session456",
            user_message="我胸痛得厉害，快帮我！",
        )

        result = await check_safety(state)

        assert result.safety_flag is not None
        assert result.safety_flag["is_urgent"] is True
        assert result.safety_flag["risk_level"] == "high"
        assert "next_node" in result

    @pytest.mark.asyncio
    async def test_non_urgent_message(self):
        """Test non-urgent message."""
        state = HealthAdvisorState(
            user_id="user123",
            session_id="session456",
            user_message="我想了解一下如何保持健康",
        )

        result = await check_safety(state)

        # Should proceed to classify_intent (handled by LLM in real implementation)
        # For MVP, we check the next_node is set
        assert "next_node" in result


class TestClassifyIntentNode:
    """Test classify_intent node."""

    @pytest.mark.asyncio
    @patch("app.agents.health_advisor.nodes.classify_intent.deepseek_client")
    async def test_intent_classification(self, mock_llm):
        """Test intent classification."""
        # Mock LLM response
        mock_llm.json_chat.return_value = {
            "intent": "general_health",
            "confidence": 0.9,
            "urgency": "low",
            "requires_medical": False,
        }

        state = HealthAdvisorState(
            user_id="user123",
            session_id="session456",
            user_message="每天喝多少水比较好？",
        )

        result = await classify_intent(state)

        assert result.intent == "general_health"
        assert result["intent_confidence"] == 0.9
        assert result["urgency"] == "low"
        assert "next_node" in result


# Run tests if executed directly
if __name__ == "__main__":
    pytest.main([__file__, "-v"])
