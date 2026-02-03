"""OpenAI LLM and TTS services."""

import asyncio
import logging

from openai import AsyncOpenAI, APIError
from src.config import Settings

logger = logging.getLogger(__name__)


class ServiceError(Exception):
    """Base exception for service errors."""

    pass


class OpenAIService:
    """Combined service for LLM and TTS operations."""

    def __init__(self, settings: Settings):
        self.api_key = settings.openai_api_key
        self.client = AsyncOpenAI(api_key=self.api_key) if self.api_key else None
        self.llm_model = settings.llm_model
        self.max_tokens = settings.llm_max_tokens
        self.temperature = settings.llm_temperature
        self.system_prompt = settings.system_prompt
        self.tts_model = settings.tts_model
        self.tts_voice = settings.tts_voice
        self.api_timeout = settings.api_timeout

    def _check_api_key(self):
        if not self.api_key:
            raise ServiceError("OPENAI_API_KEY environment variable is not set")

    async def chat(self, user_text: str, history: list[dict]) -> str:
        """Get LLM completion."""
        self._check_api_key()
        messages = [{"role": "system", "content": self.system_prompt}]
        messages.extend(history)
        messages.append({"role": "user", "content": user_text})

        try:
            async with asyncio.timeout(self.api_timeout):
                response = await self.client.chat.completions.create(
                    model=self.llm_model,
                    messages=messages,
                    max_tokens=self.max_tokens,
                    temperature=self.temperature,
                )
            return response.choices[0].message.content
        except asyncio.TimeoutError:
            logger.error(f"LLM API timeout after {self.api_timeout}s")
            raise ServiceError("Request timed out")
        except APIError as e:
            logger.error(f"LLM API error: {e}")
            raise ServiceError(f"LLM error: {e.message}") from e

    async def synthesize(self, text: str) -> bytes:
        """Convert text to speech."""
        self._check_api_key()
        try:
            async with asyncio.timeout(self.api_timeout):
                response = await self.client.audio.speech.create(
                    model=self.tts_model, voice=self.tts_voice, input=text
                )
            return response.content
        except asyncio.TimeoutError:
            logger.error(f"TTS API timeout after {self.api_timeout}s")
            raise ServiceError("Request timed out")
        except APIError as e:
            logger.error(f"TTS API error: {e}")
            raise ServiceError(f"TTS error: {e.message}") from e
