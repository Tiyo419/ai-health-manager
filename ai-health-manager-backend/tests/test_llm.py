import pytest
from unittest.mock import AsyncMock, patch, MagicMock

from app.llm.deepseek import DeepSeekClient


@pytest.fixture
def client():
    c = DeepSeekClient()
    c.llm = MagicMock()
    return c


@pytest.mark.asyncio
async def test_chat(client):
    mock_response = MagicMock()
    mock_response.content = "你好，我是AI健康管家"
    client.llm.ainvoke = AsyncMock(return_value=mock_response)
    result = await client.chat("你是健康顾问", "你好")
    assert "AI健康管家" in result


@pytest.mark.asyncio
async def test_json_chat_valid(client):
    mock_response = MagicMock()
    mock_response.content = '{"intent": "general_health", "safety_flag": null}'
    client.llm.ainvoke = AsyncMock(return_value=mock_response)
    result = await client.json_chat("分类意图", "我头疼")
    assert result["intent"] == "general_health"


@pytest.mark.asyncio
async def test_json_chat_with_code_fence(client):
    mock_response = MagicMock()
    mock_response.content = '```json\n{"intent": "nutrition"}\n```'
    client.llm.ainvoke = AsyncMock(return_value=mock_response)
    result = await client.json_chat("分类意图", "分析食物")
    assert result["intent"] == "nutrition"


@pytest.mark.asyncio
async def test_json_chat_invalid_json(client):
    mock_response = MagicMock()
    mock_response.content = "这不是JSON"
    client.llm.ainvoke = AsyncMock(return_value=mock_response)
    result = await client.json_chat("分类意图", "你好")
    assert "raw_response" in result
