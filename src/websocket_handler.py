import json
import logging
from fastapi import WebSocket, WebSocketDisconnect
from pydantic import ValidationError

from src.config import get_settings
from src.models.schemas import TextMessage, ErrorMessage
from src.services.llm_service import LLMService, LLMServiceError
from src.services.tts_service import TTSService, TTSServiceError

logger = logging.getLogger(__name__)


class WebSocketHandler:
    """Handles WebSocket connections and message processing."""

    def __init__(self):
        settings = get_settings()
        self.llm_service = LLMService(settings)
        self.tts_service = TTSService(settings)

    async def handle_connection(self, websocket: WebSocket):
        """
        Handle a WebSocket connection lifecycle.

        Maintains conversation history for multi-turn context.
        """
        await websocket.accept()
        conversation_history: list[dict] = []

        logger.info("WebSocket connection established")

        try:
            while True:
                # Receive and parse message
                data = await websocket.receive_text()

                try:
                    message_data = json.loads(data)
                    message = TextMessage(**message_data)
                except json.JSONDecodeError:
                    await self._send_error(websocket, "Invalid JSON format")
                    continue
                except ValidationError as e:
                    await self._send_error(websocket, f"Invalid message: {e.errors()}")
                    continue

                # Process through LLM
                try:
                    assistant_response = await self.llm_service.get_completion(
                        message.text, conversation_history
                    )
                except LLMServiceError as e:
                    await self._send_error(websocket, str(e))
                    continue

                # Update conversation history
                conversation_history.append({"role": "user", "content": message.text})
                conversation_history.append(
                    {"role": "assistant", "content": assistant_response}
                )

                # Synthesize speech
                try:
                    audio_data = await self.tts_service.synthesize(assistant_response)
                except TTSServiceError as e:
                    await self._send_error(websocket, str(e))
                    continue

                # Send audio response
                await websocket.send_bytes(audio_data)

        except WebSocketDisconnect:
            logger.info("WebSocket connection closed")
        except Exception as e:
            logger.error(f"Unexpected error in WebSocket handler: {e}")
            try:
                await self._send_error(websocket, "Internal server error")
            except Exception:
                pass  # Connection may already be closed

    async def _send_error(self, websocket: WebSocket, error_message: str):
        """Send an error message to the client as JSON."""
        error = ErrorMessage(error=error_message)
        await websocket.send_text(error.model_dump_json())
