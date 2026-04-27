import pytest
from unittest.mock import AsyncMock, patch

from app.agents.base import BaseAgent, AgentState
from app.agents.registry import AgentRegistry


class DummyAgentState(AgentState):
    """Dummy state for testing."""
    pass


class DummyAgent(BaseAgent):
    """Dummy agent implementation for testing."""

    def __init__(self):
        super().__init__(
            name="dummy",
            description="A dummy agent for testing",
            version="1.0.0",
        )

    def _compile_graph(self):
        """Compile the StateGraph."""
        # For testing, just return a mock
        from unittest.mock import MagicMock
        return MagicMock()

    async def process(self, state: DummyAgentState) -> DummyAgentState:
        """Process the state."""
        # Add a test marker to the state
        state["processed"] = True
        state["response"] = "Test response"
        return state


def test_base_agent_info():
    """Test that agent info is returned correctly."""
    agent = DummyAgent()
    info = agent.get_info()

    assert info["name"] == "dummy"
    assert info["description"] == "A dummy agent for testing"
    assert info["version"] == "1.0.0"


def test_agent_registry_register():
    """Test registering an agent instance."""
    registry = AgentRegistry()
    agent = DummyAgent()

    registry.register("dummy", agent)

    retrieved = registry.get("dummy")
    assert retrieved is agent


def test_agent_registry_get_nonexistent():
    """Test getting a non-existent agent returns None."""
    registry = AgentRegistry()

    result = registry.get("nonexistent")
    assert result is None


def test_agent_registry_list():
    """Test listing registered agents."""
    registry = AgentRegistry()
    agent = DummyAgent()

    registry.register("dummy", agent)

    agents = registry.list_agents()
    assert "dummy" in agents


def test_agent_registry_get_info():
    """Test getting info for all agents."""
    registry = AgentRegistry()
    agent = DummyAgent()

    registry.register("dummy", agent)

    info = registry.get_info()
    assert len(info) == 1
    assert info[0]["name"] == "dummy"


@pytest.mark.asyncio
async def test_agent_process():
    """Test agent processing."""
    agent = DummyAgent()
    state = DummyAgentState()

    result = await agent.process(state)

    assert result["processed"] is True
    assert result["response"] == "Test response"
