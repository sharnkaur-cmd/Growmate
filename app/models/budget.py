
"""Validation model for GrowMate Smart Budget Advisor."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class BudgetRequest(BaseModel):
    """Validated marketing budget allocation request."""

    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
    )

    total_budget: float = Field(gt=0, le=100_000_000)

    objective: Literal[
        "Brand Awareness",
        "Sales",
        "Engagement",
        "Lead Generation",
        "Customer Retention",
    ]

    target_group: Literal[
        "New",
        "Regular",
        "VIP",
        "Inact" \
        "ive",
        "All",
    ]

    platforms: list[
        Literal["Instagram", "Facebook", "WhatsApp"]
    ] = Field(min_length=1, max_length=3)

