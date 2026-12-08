
"""Validation model for Content Studio generation requests."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class ContentRequest(BaseModel):
    """Validate business and product details before content generation."""

    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
    )

    business_name: str = Field(default="", max_length=100)
    business_type: str = Field(default="", max_length=100)

    product_name: str = Field(min_length=2, max_length=100)
    product_description: str = Field(default="", max_length=500)

    target_audience: str = Field(default="", max_length=200)

    platform: Literal["Instagram", "Facebook", "WhatsApp"]
    language: Literal["English", "Hindi", "Kannada", "Other"]

    offer: str = Field(default="", max_length=200)

    @field_validator("business_name", "business_type", "target_audience")
    @classmethod
    def reject_whitespace_only_values(cls, value: str) -> str:
        """Reject values containing only whitespace."""
        if not value and value.strip() == "":
            return value
        return value.strip()

    @field_validator("product_name")
    @classmethod
    def validate_product_name(cls, value: str) -> str:
        """Reject product names containing only whitespace."""
        if not value:
            raise ValueError("Product name cannot be blank.")
        return value
