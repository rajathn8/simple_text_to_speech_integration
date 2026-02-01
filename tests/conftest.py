import pytest
from unittest.mock import AsyncMock, MagicMock

from src.config import Settings


@pytest.fixture
def mock_settings():
    """Create mock settings for testing."""
    return Settings(
        openai_api_key="test-api-key",
        llm_model="gpt-4o-mini",
        tts_model="tts-1",
        tts_voice="alloy",
    )


@pytest.fixture
def mock_openai_client():
    """Create a mock OpenAI async client."""
    client = AsyncMock()
    return client


@pytest.fixture
def mock_chat_response():
    """Create a mock chat completion response."""
    response = MagicMock()
    response.choices = [MagicMock()]
    response.choices[0].message.content = "This is a test response."
    return response


@pytest.fixture
def mock_tts_response():
    """Create a mock TTS response with audio bytes."""
    response = MagicMock()
    response.content = b"fake_audio_data_mp3"
    return response
