
"""Validation model for GrowMate customers."""

from datetime import date

from pydantic import BaseModel, ConfigDict, Field, field_validator


class Customer(BaseModel):
    """Validated customer information and purchase history."""

    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
    )

    name: str = Field(min_length=2, max_length=100)
    phone: str = Field(min_length=10, max_length=15)
    email: str = Field(default="", max_length=254)
    group: str = Field(default="New")

    # Optional purchase history for RFM segmentation.
    last_purchase_date: date | None = None
    total_purchases: int = Field(default=0, ge=0)
    total_spent: float = Field(default=0, ge=0)

    @field_validator("name", "phone")
    @classmethod
    def reject_blank_values(cls, value: str) -> str:
        """Reject values containing only whitespace."""
        if not value:
            raise ValueError("This field cannot be blank.")
        return value

    @field_validator("group")
    @classmethod
    def validate_group(cls, value: str) -> str:
        """Allow only supported customer groups."""
        allowed_groups = {"New", "Regular", "VIP", "Inactive"}

        if value not in allowed_groups:
            raise ValueError("Invalid customer group.")

        return value
