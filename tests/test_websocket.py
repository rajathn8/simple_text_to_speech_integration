import pytest
import json
from unittest.mock import AsyncMock, patch, MagicMock
from fastapi.testclient import TestClient

from src.services.llm_service import LLMServiceError
from src.services.tts_service import TTSServiceError


@pytest.fixture
def mock_settings():
    """Create mock settings for testing."""
    from src.config import Settings

    return Settings(
        openai_api_key="test-api-key",
        llm_model="gpt-4o-mini",
        tts_model="tts-1",
        tts_voice="alloy",
    )


@pytest.fixture
def mock_services(mock_settings):
    """Mock both LLM and TTS services and settings."""
    with patch("src.websocket_handler.get_settings") as mock_get_settings, patch(
        "src.websocket_handler.LLMService"
    ) as mock_llm_class, patch("src.websocket_handler.TTSService") as mock_tts_class:
        mock_get_settings.return_value = mock_settings

        mock_llm = MagicMock()
        mock_tts = MagicMock()

        mock_llm_class.return_value = mock_llm
        mock_tts_class.return_value = mock_tts

        # Import app after mocking
        from src.main import app

        yield {"app": app, "llm": mock_llm, "tts": mock_tts}


def test_health_check(mock_services):
    """Test health check endpoint."""
    with TestClient(mock_services["app"]) as client:
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json() == {"status": "healthy"}


def test_websocket_success(mock_services):
    """Test successful WebSocket message processing."""
    mock_services["llm"].get_completion = AsyncMock(return_value="Hello there!")
    mock_services["tts"].synthesize = AsyncMock(return_value=b"audio_data")

    with TestClient(mock_services["app"]) as client:
        with client.websocket_connect("/ws") as websocket:
            websocket.send_text(json.dumps({"text": "Hello"}))
            data = websocket.receive_bytes()

            assert data == b"audio_data"


def test_websocket_invalid_json(mock_services):
    """Test handling of invalid JSON."""
    with TestClient(mock_services["app"]) as client:
        with client.websocket_connect("/ws") as websocket:
            websocket.send_text("not valid json")
            data = websocket.receive_text()

            response = json.loads(data)
            assert "error" in response
            assert "Invalid JSON" in response["error"]


def test_websocket_missing_text_field(mock_services):
    """Test handling of missing text field."""
    with TestClient(mock_services["app"]) as client:
        with client.websocket_connect("/ws") as websocket:
            websocket.send_text(json.dumps({"wrong_field": "Hello"}))
            data = websocket.receive_text()

            response = json.loads(data)
            assert "error" in response
            assert "Invalid message" in response["error"]


def test_websocket_empty_text(mock_services):
    """Test handling of empty text field."""
    with TestClient(mock_services["app"]) as client:
        with client.websocket_connect("/ws") as websocket:
            websocket.send_text(json.dumps({"text": ""}))
            data = websocket.receive_text()

            response = json.loads(data)
            assert "error" in response


def test_websocket_llm_error(mock_services):
    """Test handling of LLM service error."""
    mock_services["llm"].get_completion = AsyncMock(
        side_effect=LLMServiceError("LLM failed")
    )

    with TestClient(mock_services["app"]) as client:
        with client.websocket_connect("/ws") as websocket:
            websocket.send_text(json.dumps({"text": "Hello"}))
            data = websocket.receive_text()

            response = json.loads(data)
            assert "error" in response
            assert "LLM failed" in response["error"]


def test_websocket_tts_error(mock_services):
    """Test handling of TTS service error."""
    mock_services["llm"].get_completion = AsyncMock(return_value="Hello there!")
    mock_services["tts"].synthesize = AsyncMock(
        side_effect=TTSServiceError("TTS failed")
    )

    with TestClient(mock_services["app"]) as client:
        with client.websocket_connect("/ws") as websocket:
            websocket.send_text(json.dumps({"text": "Hello"}))
            data = websocket.receive_text()

            response = json.loads(data)
            assert "error" in response
            assert "TTS failed" in response["error"]


def test_websocket_multi_turn_conversation(mock_services):
    """Test multi-turn conversation maintains history."""
    call_count = 0

    async def mock_completion(text, history):
        nonlocal call_count
        call_count += 1
        if call_count == 1:
            assert len(history) == 0
            return "First response"
        else:
            assert len(history) == 2  # Previous user + assistant messages
            assert history[0]["content"] == "First message"
            assert history[1]["content"] == "First response"
            return "Second response"

    mock_services["llm"].get_completion = AsyncMock(side_effect=mock_completion)
    mock_services["tts"].synthesize = AsyncMock(return_value=b"audio")

    with TestClient(mock_services["app"]) as client:
        with client.websocket_connect("/ws") as websocket:
            # First message
            websocket.send_text(json.dumps({"text": "First message"}))
            websocket.receive_bytes()

            # Second message
            websocket.send_text(json.dumps({"text": "Second message"}))
            websocket.receive_bytes()

    assert call_count == 2
