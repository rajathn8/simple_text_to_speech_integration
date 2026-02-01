import pytest
from unittest.mock import AsyncMock, patch, MagicMock
from openai import APIError

from src.services.tts_service import TTSService, TTSServiceError


@pytest.fixture
def tts_service(mock_settings):
    """Create TTS service with mocked client."""
    with patch("src.services.tts_service.AsyncOpenAI") as mock_client_class:
        service = TTSService(mock_settings)
        yield service


@pytest.mark.asyncio
async def test_synthesize_success(tts_service, mock_tts_response):
    """Test successful speech synthesis."""
    tts_service.client.audio.speech.create = AsyncMock(return_value=mock_tts_response)

    result = await tts_service.synthesize("Hello, world!")

    assert result == b"fake_audio_data_mp3"
    tts_service.client.audio.speech.create.assert_called_once_with(
        model="tts-1",
        voice="alloy",
        input="Hello, world!",
    )


@pytest.mark.asyncio
async def test_synthesize_api_error(tts_service):
    """Test handling of OpenAI API error."""
    mock_request = MagicMock()
    api_error = APIError(
        message="Invalid request",
        request=mock_request,
        body=None,
    )
    tts_service.client.audio.speech.create = AsyncMock(side_effect=api_error)

    with pytest.raises(TTSServiceError) as exc_info:
        await tts_service.synthesize("Hello")

    assert "Failed to synthesize speech" in str(exc_info.value)


@pytest.mark.asyncio
async def test_synthesize_unexpected_error(tts_service):
    """Test handling of unexpected errors."""
    tts_service.client.audio.speech.create = AsyncMock(
        side_effect=Exception("Unexpected error")
    )

    with pytest.raises(TTSServiceError) as exc_info:
        await tts_service.synthesize("Hello")

    assert "Unexpected error" in str(exc_info.value)
