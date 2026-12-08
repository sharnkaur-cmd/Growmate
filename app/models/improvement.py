
"""Validation model for AI campaign improvement requests."""

from pydantic import BaseModel, ConfigDict, Field


class ImprovementRequest(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
    )

    campaign_id: str = Field(min_length=1, max_length=150)
