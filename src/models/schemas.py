from pydantic import BaseModel, Field


class TextMessage(BaseModel):
    """Incoming message from client containing text to process."""

    text: str = Field(..., min_length=1, description="Text to send to the LLM")


class ErrorMessage(BaseModel):
    """Error response sent to client."""

    error: str = Field(..., description="Error message describing what went wrong")
