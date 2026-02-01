import pytest
from unittest.mock import AsyncMock, patch, MagicMock
from openai import APIError

from src.services.llm_service import LLMService, LLMServiceError


@pytest.fixture
def llm_service(mock_settings):
    """Create LLM service with mocked client."""
    with patch("src.services.llm_service.AsyncOpenAI") as mock_client_class:
        service = LLMService(mock_settings)
        yield service


@pytest.mark.asyncio
async def test_get_completion_success(llm_service, mock_chat_response):
    """Test successful completion request."""
    llm_service.client.chat.completions.create = AsyncMock(
        return_value=mock_chat_response
    )

    result = await llm_service.get_completion("Hello", [])

    assert result == "This is a test response."
    llm_service.client.chat.completions.create.assert_called_once()


@pytest.mark.asyncio
async def test_get_completion_with_history(llm_service, mock_chat_response):
    """Test completion request with conversation history."""
    llm_service.client.chat.completions.create = AsyncMock(
        return_value=mock_chat_response
    )

    history = [
        {"role": "user", "content": "Previous message"},
        {"role": "assistant", "content": "Previous response"},
    ]

    result = await llm_service.get_completion("New message", history)

    assert result == "This is a test response."

    # Verify messages include system prompt, history, and new message
    call_args = llm_service.client.chat.completions.create.call_args
    messages = call_args.kwargs["messages"]

    assert messages[0]["role"] == "system"
    assert messages[1] == {"role": "user", "content": "Previous message"}
    assert messages[2] == {"role": "assistant", "content": "Previous response"}
    assert messages[3] == {"role": "user", "content": "New message"}


@pytest.mark.asyncio
async def test_get_completion_api_error(llm_service):
    """Test handling of OpenAI API error."""
    mock_request = MagicMock()
    api_error = APIError(
        message="Rate limit exceeded",
        request=mock_request,
        body=None,
    )
    llm_service.client.chat.completions.create = AsyncMock(side_effect=api_error)

    with pytest.raises(LLMServiceError) as exc_info:
        await llm_service.get_completion("Hello", [])

    assert "Failed to get LLM response" in str(exc_info.value)


@pytest.mark.asyncio
async def test_get_completion_unexpected_error(llm_service):
    """Test handling of unexpected errors."""
    llm_service.client.chat.completions.create = AsyncMock(
        side_effect=Exception("Unexpected error")
    )

    with pytest.raises(LLMServiceError) as exc_info:
        await llm_service.get_completion("Hello", [])

    assert "Unexpected error" in str(exc_info.value)
