
"""Validation model for GrowMate marketing campaigns."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class Campaign(BaseModel):
    """Validated data for a marketing campaign."""

    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
    )

    campaign_name: str = Field(min_length=2, max_length=100)
    product_id: str = Field(min_length=1, max_length=150)
    objective: Literal[
        "Brand Awareness",
        "Sales",
        "Engagement",
        "Lead Generation",
        "Customer Retention",
    ]
    platform: Literal["Instagram", "Facebook", "WhatsApp"]
    target_group: Literal["New", "Regular", "VIP", "Inactive", "All"]
    budget: float = Field(gt=0, le=100_000_000)
    duration_days: int = Field(ge=1, le=90)

    @field_validator("campaign_name", "product_id")
    @classmethod
    def reject_blank_values(cls, value: str) -> str:
        if not value:
            raise ValueError("This field cannot be blank.")
        return value
