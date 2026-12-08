
"""Validation model for a GrowMate business profile."""

from pydantic import BaseModel, ConfigDict, Field, field_validator


class BusinessProfile(BaseModel):
    """Validated information about a small business."""

    model_config = ConfigDict(str_strip_whitespace=True)

    business_name: str = Field(min_length=2, max_length=100)
    business_type: str = Field(min_length=2, max_length=60)
    description: str = Field(default="", max_length=500)
    city: str = Field(min_length=2, max_length=80)
    target_audience: str = Field(min_length=2, max_length=200)

    @field_validator(
        "business_name",
        "business_type",
        "city",
        "target_audience",
    )
    @classmethod
    def reject_blank_values(cls, value: str) -> str:
        """Reject values containing only whitespace."""
        if not value:
            raise ValueError("This field cannot be blank.")
        return value
