import logging
from openai import AsyncOpenAI, APIError

from src.config import Settings

logger = logging.getLogger(__name__)


class LLMService:
    """Service for interacting with OpenAI Chat Completions API."""

    def __init__(self, settings: Settings):
        self.client = AsyncOpenAI(api_key=settings.openai_api_key)
        self.model = settings.llm_model
        self.max_tokens = settings.llm_max_tokens
        self.temperature = settings.llm_temperature
        self.system_prompt = settings.system_prompt

    async def get_completion(
        self, user_text: str, conversation_history: list[dict]
    ) -> str:
        """
        Get a completion from the OpenAI Chat API.

        Args:
            user_text: The user's input text
            conversation_history: List of previous messages in the conversation

        Returns:
            The assistant's response text

        Raises:
            LLMServiceError: If the API call fails
        """
        messages = [{"role": "system", "content": self.system_prompt}]
        messages.extend(conversation_history)
        messages.append({"role": "user", "content": user_text})

        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                max_tokens=self.max_tokens,
                temperature=self.temperature,
            )
            return response.choices[0].message.content

        except APIError as e:
            logger.error(f"OpenAI API error: {e}")
            raise LLMServiceError(f"Failed to get LLM response: {e.message}") from e
        except Exception as e:
            logger.error(f"Unexpected error in LLM service: {e}")
            raise LLMServiceError(f"Unexpected error: {str(e)}") from e


class LLMServiceError(Exception):
    """Exception raised when LLM service encounters an error."""

    pass
