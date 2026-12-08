
"""Validation model for AI Advisor Chatbot messages."""

from pydantic import BaseModel, ConfigDict, Field, field_validator


class AdvisorChatRequest(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
    )

    message: str = Field(min_length=2, max_length=2000)

    @field_validator("message")
    @classmethod
    def reject_blank_message(cls, value: str) -> str:
        if not value:
            raise ValueError("Message cannot be blank.")
        return value
