
"""AI Advisor Chatbot service for GrowMate."""

from app.services.content_studio import generate_ai_response


def build_advisor_prompt(
    message: str,
    business_profile,
    products: list,
    campaigns: list,
) -> str:
    """Build a marketing prompt using the saved business information."""

    # BusinessProfile is a Pydantic model, so access its attributes directly.
    business_context = {
        "business_name": business_profile.business_name,
        "business_type": business_profile.business_type,
        "description": business_profile.description,
        "city": business_profile.city,
        "target_audience": business_profile.target_audience,
    }

    # Convert saved product information into prompt-friendly dictionaries.
    product_context = [
        {
            "name": product.get("name"),
            "category": product.get("category"),
            "selling_price": product.get("selling_price"),
            "cost_price": product.get("cost_price"),
        }
        for product in products
    ]

    # Convert saved campaign information into prompt-friendly dictionaries.
    campaign_context = [
        {
            "campaign_name": campaign.get("campaign_name"),
            "objective": campaign.get("objective"),
            "platform": campaign.get("platform"),
            "target_group": campaign.get("target_group"),
            "budget": campaign.get("budget"),
        }
        for campaign in campaigns
    ]

    return f"""
You are GrowMate AI, a practical and friendly marketing advisor
for small businesses.

Help the business owner with simple, affordable and actionable advice.

BUSINESS PROFILE:
{business_context}

SAVED PRODUCTS:
{product_context}

SAVED CAMPAIGNS:
{campaign_context}

USER QUESTION:
{message}

IMPORTANT RULES:
1. Use the supplied business information when relevant.
2. Never invent sales, customers, campaign results or business facts.
3. If information is missing, clearly say it is unavailable.
4. Give practical suggestions suitable for a small business.
5. Explain marketing terms in simple language.
6. Keep the response clear, structured and easy to read.
7. Do not guarantee sales, revenue or marketing success.
8. Never recommend discounts without considering product costs.
9. Answer the user's actual question directly.
10. Use readable Markdown with short headings and bullet points.

Respond in a friendly, professional and helpful tone.
"""


def get_advisor_response(
    message: str,
    business_profile,
    products: list,
    campaigns: list,
) -> str:
    """Generate an AI marketing response using Gemini."""

    prompt = build_advisor_prompt(
        message=message,
        business_profile=business_profile,
        products=products,
        campaigns=campaigns,
    )

    return generate_ai_response(prompt)
