
"""Check Gemini image generation without exposing the API key."""

import os
from io import BytesIO

from dotenv import load_dotenv
from google import genai
from PIL import Image


def main():
    load_dotenv()

    api_key = os.getenv("GEMINI_API_KEY")
    model = os.getenv(
        "GEMINI_IMAGE_MODEL",
        "gemini-3.1-flash-image",
    )

    if not api_key:
        print("ERROR: GEMINI_API_KEY is missing.")
        return

    client = genai.Client(api_key=api_key)

    print("Testing Gemini image generation...")
    print("Model:", model)

    response = client.models.generate_content(
        model=model,
        contents=(
            "Create a professional promotional photograph of "
            "a freshly baked chocolate cake on a bakery display. "
            "Use warm natural lighting and an elegant background. "
            "Do not include text or logos."
        ),
        config={
            "response_modalities": ["TEXT", "IMAGE"],
        },
    )

    for part in response.parts:
        if part.inline_data:
            image = Image.open(
                BytesIO(part.inline_data.data)
            )
            image.save("gemini_image_test.png")
            print("SUCCESS: Image generated.")
            print("Saved: gemini_image_test.png")
            return

    print("No image was returned. Check model access and API limits.")


if __name__ == "__main__":
    main()
