
"""Generate marketing content using multiple Gemini API keys."""

import os

from dotenv import load_dotenv
from google import genai
from google.genai.errors import APIError

RETRYABLE_ERROR_CODES = {404, 429, 500, 502, 503, 504}


def get_gemini_api_keys() -> list[str]:
    """Load configured Gemini API keys without exposing them."""
    load_dotenv()

    multiple_keys = os.getenv("GEMINI_API_KEYS", "")
    single_key = os.getenv("GEMINI_API_KEY", "")

    keys = [
        key.strip()
        for key in multiple_keys.split(",")
        if key.strip()
    ]

    if not keys and single_key.strip():
        keys = [single_key.strip()]

    if not keys:
        raise RuntimeError("Gemini API keys are not configured.")

    return keys


def generate_marketing_content(
    business_name: str,
    business_type: str,
    product_name: str,
    product_description: str,
    target_audience: str,
    platform: str,
    language: str,
    offer: str = "",
) -> str:
    """Generate marketing copy and a promotional image prompt."""

    load_dotenv()

    model = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
    api_keys = get_gemini_api_keys()

    prompt = f"""
You are GrowMate, an AI marketing assistant for small businesses.

BUSINESS INFORMATION
Business name: {business_name}
Business type: {business_type}
Product or service: {product_name}
Description: {product_description}
Target audience: {target_audience}
Platform: {platform}
Language: {language}
Offer: {offer if offer else "No offer provided"}

Create:
1. An engaging platform-specific caption.
2. A clear call to action.
3. Eight to twelve relevant hashtags.
4. A short WhatsApp promotional message.
5. Three creative social media post ideas.
6. A detailed AI image-generation prompt.
7. A short poster headline.

RULES
- Write in the requested language.
- Never invent prices, discounts, features or achievements.
- Do not invent reviews or customer results.
- Do not claim an offer exists if none was provided.
- Make the image prompt visually descriptive.

Use these headings:
CAPTION:
CALL TO ACTION:
HASHTAGS:
WHATSAPP MESSAGE:
POST IDEAS:
IMAGE GENERATION PROMPT:
POSTER HEADLINE:
"""

    last_error = None

    for api_key in api_keys:
        try:
            client = genai.Client(api_key=api_key)

            response = client.models.generate_content(
                model=model,
                contents=prompt,
            )

            content = response.text

            if not content or not content.strip():
                raise RuntimeError(
                    "Gemini returned empty marketing content."
                )

            return content.strip()

        except APIError as error:
            last_error = error

            if error.code in RETRYABLE_ERROR_CODES:
                continue

            raise RuntimeError(
                "Gemini rejected the request. Check API access and settings."
            ) from error

    if last_error and last_error.code == 429:
        raise RuntimeError(
            "Gemini quota is unavailable for all configured projects. "
            "Check project quotas and try again later."
        ) from last_error

    raise RuntimeError(
        "Gemini is temporarily unavailable. Please try again later."
    ) from last_error


def generate_ai_response(prompt: str) -> str:
    """Generate a Gemini response using the existing API key configuration."""

    import os

    from google import genai
    from google.genai.errors import APIError

    model = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
    api_keys = get_gemini_api_keys()

    retryable_codes = {404,429, 500, 502, 503, 504}

    for api_key in api_keys:
        try:
            client = genai.Client(api_key=api_key)

            response = client.models.generate_content(
                model=model,
                contents=prompt,
            )

            content = (response.text or "").strip()

            if not content:
                raise RuntimeError("Gemini returned an empty response.")

            return content

        except APIError as error:
            if getattr(error, "code", None) not in retryable_codes:
                raise RuntimeError(
                    "Gemini rejected the improvement request."
                ) from error

    raise RuntimeError(
        "Gemini is temporarily unavailable. Please try again later."
    )

