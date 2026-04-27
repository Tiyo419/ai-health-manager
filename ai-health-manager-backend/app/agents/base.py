"""Base Agent class for LangGraph-based agents."""

from abc import ABC, abstractmethod
from typing import Any, Optional

from langgraph.graph import StateGraph


class AgentState(dict):
    """Base state schema for all agents.

    All agent states should extend this class.
    """
    pass


class BaseAgent(ABC):
    """Abstract base class for all health agents.

    Attributes:
        name: Unique agent identifier (e.g., "health_advisor")
        description: Human-readable description
        version: Agent version for compatibility
        graph: Compiled LangGraph instance
    """

    def __init__(
        self,
        name: str,
        description: str,
        version: str = "1.0.0",
    ):
        self.name = name
        self.description = description
        self.version = version
        self._graph: Optional[Any] = None

    @property
    def graph(self) -> Any:
        """Get or compile the LangGraph.应对高并发"""
        if self._graph is None:
            self._graph = self._compile_graph()
        return self._graph

    @abstractmethod
    def _compile_graph(self) -> Any:
        """Compile the StateGraph into a runnable.

        Returns:
            Compiled LangGraph instance
        """
        pass

    @abstractmethod
    async def process(self, state: AgentState) -> AgentState:
        """Main entry point for agent processing.
        异步处理
        Args:
            state: Current agent state

        Returns:
            Updated state with agent's response
        """
        pass

    def get_info(self) -> dict:
        """Get agent metadata."""
        return {
            "name": self.name,
            "description": self.description,
            "version": self.version,
        }
