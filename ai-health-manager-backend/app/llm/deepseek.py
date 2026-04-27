import json
import logging

from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage

from app.config import settings

logger = logging.getLogger(__name__)


class DeepSeekClient:
    def __init__(self):
        self.llm = ChatOpenAI(
            model=settings.deepseek_model,
            openai_api_key=settings.deepseek_api_key,
            openai_api_base=settings.deepseek_base_url,
            temperature=0.7,
            max_tokens=2048,
        )

    async def chat(self, system_prompt: str, user_message: str) -> str:
        """Send a chat message and return the text response."""
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=user_message),
        ]
        response = await self.llm.ainvoke(messages)
        return response.content

    async def json_chat(self, system_prompt: str, user_message: str) -> dict:
        """Send a chat message and parse the response as JSON."""
        raw = await self.chat(system_prompt, user_message)
        text = raw.strip()
        if text.startswith("```"):
            lines = text.split("\n")
            lines = [l for l in lines if not l.strip().startswith("```")]
            text = "\n".join(lines)
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            logger.warning("Failed to parse LLM JSON response: %s", text[:200])
            return {"raw_response": raw}


deepseek_client = DeepSeekClient()
