"""Tests for OpenAI services."""

import asyncio
import pytest
from unittest.mock import AsyncMock, patch, MagicMock
from openai import APIError

from src.config import Settings
from src.services import OpenAIService, ServiceError


@pytest.fixture
def settings():
    return Settings(openai_api_key="test-key", api_timeout=30.0)


@pytest.fixture
def service(settings):
    with patch("src.services.AsyncOpenAI"):
        yield OpenAIService(settings)


@pytest.mark.asyncio
async def test_chat_success(service):
    response = MagicMock()
    response.choices = [MagicMock()]
    response.choices[0].message.content = "Hello!"
    service.client.chat.completions.create = AsyncMock(return_value=response)

    result = await service.chat("Hi", [])
    assert result == "Hello!"


@pytest.mark.asyncio
async def test_chat_with_history(service):
    response = MagicMock()
    response.choices = [MagicMock()]
    response.choices[0].message.content = "Response"
    service.client.chat.completions.create = AsyncMock(return_value=response)

    history = [
        {"role": "user", "content": "First"},
        {"role": "assistant", "content": "Reply"},
    ]
    await service.chat("Second", history)

    call_args = service.client.chat.completions.create.call_args
    messages = call_args.kwargs["messages"]
    assert len(messages) == 4  # system + 2 history + new


@pytest.mark.asyncio
async def test_chat_api_error(service):
    service.client.chat.completions.create = AsyncMock(
        side_effect=APIError(message="Error", request=MagicMock(), body=None)
    )
    with pytest.raises(ServiceError):
        await service.chat("Hi", [])


@pytest.mark.asyncio
async def test_synthesize_success(service):
    response = MagicMock()
    response.content = b"audio_data"
    service.client.audio.speech.create = AsyncMock(return_value=response)

    result = await service.synthesize("Hello")
    assert result == b"audio_data"


@pytest.mark.asyncio
async def test_synthesize_api_error(service):
    service.client.audio.speech.create = AsyncMock(
        side_effect=APIError(message="Error", request=MagicMock(), body=None)
    )
    with pytest.raises(ServiceError):
        await service.synthesize("Hello")


@pytest.mark.asyncio
async def test_chat_timeout(service):
    """Test that timeout raises ServiceError."""
    service.api_timeout = 0.001

    async def slow_response(*args, **kwargs):
        await asyncio.sleep(1)
        return MagicMock()

    service.client.chat.completions.create = slow_response

    with pytest.raises(ServiceError):
        await service.chat("Hi", [])


@pytest.mark.asyncio
async def test_synthesize_timeout(service):
    """Test that TTS timeout raises ServiceError."""
    service.api_timeout = 0.001

    async def slow_response(*args, **kwargs):
        await asyncio.sleep(1)
        return MagicMock(content=b"audio")

    service.client.audio.speech.create = slow_response

    with pytest.raises(ServiceError):
        await service.synthesize("Hello")
