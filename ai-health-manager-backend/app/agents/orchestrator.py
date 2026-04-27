"""Agent Orchestrator for coordinating multi-agent workflows."""

import asyncio
import logging
from typing import Any

from app.agents.registry import agent_registry

logger = logging.getLogger(__name__)


class AgentOrchestrator:
    """Orchestrator for multi-agent coordination."""

    def __init__(self, timeout_seconds: int = 30, max_retries: int = 1):
        self.timeout_seconds = timeout_seconds
        self.max_retries = max_retries

    async def dispatch(
        self,
        tasks: list[dict],
        user_profile: dict,
        prior_results: dict | None = None
    ) -> dict[str, Any]:
        """Dispatch tasks to agents."""
        logger.info(f"Dispatching {len(tasks)} tasks")

        completed = prior_results or {}
        failed = {}

        # Execute all tasks in parallel (no dependencies for now)
        async def run_task(task: dict) -> tuple[str, dict, str | None]:
            agent_name = task["agent"]
            payload = task.get("payload", {})
            payload["user_profile"] = user_profile
            payload["prior_results"] = completed

            agent = agent_registry.get(agent_name)
            if not agent:
                return agent_name, {}, f"Agent {agent_name} not found"

            try:
                result = await asyncio.wait_for(
                    agent.ainvoke(payload),#ainvoke 的全称是 Asynchronous Invoke（异步调用）
                    timeout=self.timeout_seconds
                )
                return agent_name, result, None
            except asyncio.TimeoutError:
                return agent_name, {}, f"Timeout ({self.timeout_seconds}s)"
            except Exception as e:
                return agent_name, {}, str(e)

        results = await asyncio.gather(*[run_task(t) for t in tasks])

        for agent_name, result, error in results:
            if error:
                failed[agent_name] = error
                logger.error(f"Task {agent_name} failed: {error}")
            else:
                completed[agent_name] = result
                logger.info(f"Task {agent_name} completed")

        return {
            "completed": completed,
            "failed": failed,
            "success": len(failed) == 0
        }


# Global orchestrator instance
orchestrator = AgentOrchestrator()
