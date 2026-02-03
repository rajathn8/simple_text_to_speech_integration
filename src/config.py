from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import lru_cache


class Settings(BaseSettings):
    """Application configuration loaded from environment variables."""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    openai_api_key: str = ""

    # LLM Configuration
    llm_model: str = "gpt-4o-mini"
    llm_max_tokens: int = 500
    llm_temperature: float = 0.7

    # TTS Configuration
    tts_model: str = "tts-1"
    tts_voice: str = "alloy"

    # Timeout (seconds)
    api_timeout: float = 30.0

    # System prompt optimized for spoken responses
    system_prompt: str = (
        "You are a helpful assistant. Keep your responses concise and conversational, "
        "as they will be spoken aloud. Avoid using markdown, bullet points, or other "
        "formatting that doesn't translate well to speech. Use natural speech patterns "
        "and keep responses brief unless more detail is specifically requested."
    )


@lru_cache
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()
