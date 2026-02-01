import logging
from openai import AsyncOpenAI, APIError

from src.config import Settings

logger = logging.getLogger(__name__)


class TTSService:
    """Service for interacting with OpenAI Text-to-Speech API."""

    def __init__(self, settings: Settings):
        self.client = AsyncOpenAI(api_key=settings.openai_api_key)
        self.model = settings.tts_model
        self.voice = settings.tts_voice

    async def synthesize(self, text: str) -> bytes:
        """
        Synthesize speech from text using OpenAI TTS API.

        Args:
            text: The text to convert to speech

        Returns:
            Audio data as bytes (MP3 format)

        Raises:
            TTSServiceError: If the API call fails
        """
        try:
            response = await self.client.audio.speech.create(
                model=self.model,
                voice=self.voice,
                input=text,
            )
            return response.content

        except APIError as e:
            logger.error(f"OpenAI TTS API error: {e}")
            raise TTSServiceError(f"Failed to synthesize speech: {e.message}") from e
        except Exception as e:
            logger.error(f"Unexpected error in TTS service: {e}")
            raise TTSServiceError(f"Unexpected error: {str(e)}") from e


class TTSServiceError(Exception):
    """Exception raised when TTS service encounters an error."""

    pass
