"""Tests for main application endpoints."""

import pytest
import json
from unittest.mock import AsyncMock, patch, MagicMock
from fastapi.testclient import TestClient

from src.services import ServiceError


@pytest.fixture
def mock_service():
    with patch("src.main.get_settings") as mock_settings, patch(
        "src.main.OpenAIService"
    ) as mock_class:
        mock_settings.return_value = MagicMock(openai_api_key="test")
        mock_svc = MagicMock()
        mock_class.return_value = mock_svc
        from src.main import app

        yield {"app": app, "service": mock_svc}


def test_health(mock_service):
    with TestClient(mock_service["app"]) as client:
        r = client.get("/health")
        assert r.status_code == 200
        assert r.json()["status"] == "healthy"


def test_chat_success(mock_service):
    mock_service["service"].chat = AsyncMock(return_value="Hello!")
    with TestClient(mock_service["app"]) as client:
        r = client.post("/chat", json={"text": "Hi"})
        assert r.json() == {"response": "Hello!"}


def test_tts_success(mock_service):
    mock_service["service"].chat = AsyncMock(return_value="Hello!")
    mock_service["service"].synthesize = AsyncMock(return_value=b"audio")
    with TestClient(mock_service["app"]) as client:
        r = client.post("/tts", json={"text": "Hi"})
        assert r.content == b"audio"


def test_websocket_success(mock_service):
    mock_service["service"].chat = AsyncMock(return_value="Hello!")
    mock_service["service"].synthesize = AsyncMock(return_value=b"audio")
    with TestClient(mock_service["app"]) as client:
        with client.websocket_connect("/ws") as ws:
            ws.send_text(json.dumps({"text": "Hi"}))
            assert ws.receive_bytes() == b"audio"


def test_websocket_invalid_json(mock_service):
    with TestClient(mock_service["app"]) as client:
        with client.websocket_connect("/ws") as ws:
            ws.send_text("invalid")
            r = json.loads(ws.receive_text())
            assert "error" in r


def test_websocket_missing_text(mock_service):
    with TestClient(mock_service["app"]) as client:
        with client.websocket_connect("/ws") as ws:
            ws.send_text(json.dumps({"foo": "bar"}))
            r = json.loads(ws.receive_text())
            assert "error" in r


def test_websocket_service_error(mock_service):
    mock_service["service"].chat = AsyncMock(side_effect=ServiceError("Failed"))
    with TestClient(mock_service["app"]) as client:
        with client.websocket_connect("/ws") as ws:
            ws.send_text(json.dumps({"text": "Hi"}))
            r = json.loads(ws.receive_text())
            assert "error" in r


def test_websocket_multi_turn(mock_service):
    call_count = [0]

    async def mock_chat(text, history):
        call_count[0] += 1
        if call_count[0] == 2:
            assert len(history) == 2
        return f"Response {call_count[0]}"

    mock_service["service"].chat = AsyncMock(side_effect=mock_chat)
    mock_service["service"].synthesize = AsyncMock(return_value=b"audio")

    with TestClient(mock_service["app"]) as client:
        with client.websocket_connect("/ws") as ws:
            ws.send_text(json.dumps({"text": "First"}))
            ws.receive_bytes()
            ws.send_text(json.dumps({"text": "Second"}))
            ws.receive_bytes()

    assert call_count[0] == 2
