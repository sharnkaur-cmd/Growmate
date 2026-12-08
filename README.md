# GrowMate AI
### Marketing that grows with you

**Live demo:** https://growmate-red.vercel.app/
**Repository:** https://github.com/sharnkaur-cmd/Growmate

> Built for the **MarketMate AI – Smart Marketing Assistant for Small Businesses** problem statement (Business + AI, Marketing, Web Development).

GrowMate is an affordable, easy-to-use AI marketing platform that lets a small business owner create a profile, generate content, plan campaigns, understand customers, design safe offers and learn from real campaign results, without hiring a marketing agency.

<!-- TODO: add a hero screenshot or GIF here: ![GrowMate dashboard](docs/screenshots/dashboard.png) -->

---

## Table of Contents
1. [The Problem](#the-problem)
2. [Problem Statement Coverage](#problem-statement-coverage)
3. [Key Features](#key-features)
4. [Design Principle: Honest Data](#design-principle-honest-data)
5. [Technology Stack](#technology-stack)
6. [Architecture & Project Structure](#architecture--project-structure)
7. [Getting Started](#getting-started)
8. [Environment Variables](#environment-variables)
9. [Testing](#testing)
10. [Deployment](#deployment)
11. [Security](#security)
12. [Accessibility](#accessibility)
13. [Business Model](#business-model)
14. [Competitor Comparison](#competitor-comparison)
15. [Scalability & Roadmap](#scalability--roadmap)
16. [Known Limitations](#known-limitations)

---

## The Problem

Local shops, cafés, restaurants and home-based businesses struggle to promote themselves online. They cannot afford agencies, and they lack the knowledge to create engaging content, understand their customers or run effective campaigns.

## Problem Statement Coverage

| # | Core requirement | GrowMate feature | Route |
|---|---|---|---|
| 1 | Business profile | Business Profile | `/business-profile` |
| 2 | Social media captions & promo content | AI Content Studio | `/content-studio` |
| 3 | Campaign suggestions by product & audience | Campaign Planner | `/campaigns` |
| 4 | Identify potential customer groups | Customer Segmentation | `/customers` |
| 5 | Promotional offers & discounts | Margin-Safe Offer Engine | `/offers` |
| 6 | Basic marketing analytics | Analytics Dashboard + Campaign Results | `/analytics`, `/campaign-results` |
| 7 | Improvements from campaign results | AI Improvement Coach | `/improvement-coach` |

Additional features: Products & Services, Smart Budget Advisor, AI Advisor Chat, Campaign Experiment Lab, Business Model page, Pricing Plans.

## Key Features

- **Business Profile:** category, audience and marketing goals that personalise every recommendation.
- **Products & Services:** catalog with descriptions and prices that feeds content and offers.
- **AI Content Studio:** captions, promotional messages, hashtags and post ideas (Gemini) for Instagram, Facebook and WhatsApp.
- **Campaign Planner:** plan campaigns around products, goals and audience.
- **Customer Segmentation:** group customers with Pandas and scikit-learn.
- **Margin-Safe Offer Engine:** checks estimated profit margin before recommending a discount.
- **Smart Budget Advisor:** suggests how to split a marketing budget.
- **Analytics Dashboard:** performance built only from results you record.
- **AI Improvement Coach:** turns recorded results into practical suggestions.
- **AI Advisor Chat:** marketing Q&A grounded in your business profile.
- **Campaign Experiment Lab:** compare campaign variations using recorded results.

## Design Principle: Honest Data

GrowMate never invents performance numbers. Empty dashboards show **"Awaiting data"** until real results are recorded, and estimates are labelled as estimates. Business owners should be able to trust the numbers they see.

<!-- TODO: if you add a "Load demo data" mode, document it here and clearly label sample data as sample. -->

## Technology Stack

| Layer | Technologies |
|---|---|
| Frontend | HTML5, CSS3, JavaScript, Jinja2 templates |
| Backend | Python, Flask, REST API |
| Database | Firebase |
| AI | Google Gemini API |
| Data / ML | Pandas, scikit-learn |
| Validation | Pydantic |
| Deployment | Vercel, GitHub |

## Architecture & Project Structure

The backend is layered: **routes** handle HTTP, **services** hold business logic, **repositories** handle data access, and **models** (Pydantic) validate data.

```text
Growmate/
├── api/
│   └── index.py          # Vercel entry point
├── app/
│   ├── models/           # Pydantic schemas
│   ├── repositories/     # Firebase data access
│   ├── routes/           # Flask blueprints
│   ├── services/         # Business logic, AI, segmentation, offers
│   └── __init__.py       # App factory
├── data/
├── static/
│   ├── css/
│   └── js/
├── templates/            # Jinja2 pages
├── tests/
├── .env.example
├── requirements.txt
├── requirements-dev.txt
├── run.py
├── vercel.json
└── README.md
```

<!-- TODO: add an architecture diagram: Browser → Flask routes → Services → (Gemini | Firebase) -->

## Getting Started

**Prerequisites:** Python 3.10+, a Gemini API key, a Firebase project.

```bash
git clone https://github.com/sharnkaur-cmd/Growmate.git
cd Growmate

python -m venv .venv

# Windows PowerShell
.venv\Scripts\Activate
# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt
cp .env.example .env     # Windows: copy .env.example .env
python run.py
```

Open http://127.0.0.1:5000

## Environment Variables

Copy `.env.example` to `.env` and fill in the values. **Never commit `.env`.**

| Variable | Purpose |
|---|---|
| `GEMINI_API_KEY` | Google Gemini access (server-side only) |
| `FIREBASE_*` | Firebase credentials |
| `SECRET_KEY` | Flask session signing |

> Replace the names above with the exact ones in your `.env.example`.

## Testing

```bash
pip install -r requirements-dev.txt
pytest
```

<!-- TODO: list what is covered (e.g. margin calculation, segmentation, analytics math, API routes) and add a coverage badge or CI status. -->

## Deployment

Deployed on Vercel using `api/index.py` and `vercel.json`. Add every variable from the table above under **Project Settings → Environment Variables**, then redeploy.

## Security

- API keys and credentials live in environment variables and are never exposed to the browser.
- `.env` is excluded through `.gitignore`.
- Request data is validated with Pydantic.

<!-- TODO: only list what is true. Consider: authentication, per-user data isolation, rate limiting on AI endpoints, security headers. -->

## Accessibility

<!-- TODO: after running Lighthouse and axe, summarise results: keyboard navigation, semantic landmarks, colour contrast, alt text, reduced motion. -->

## Business Model

**Target customers:** cafés, restaurants, local retailers, salons, bakeries and home-based sellers in India, typically with 1–20 employees and no marketing staff.

**Revenue:** short-term subscription plans.

| Plan | Price | Duration |
|---|---:|---:|
| Starter | ₹499 | 7 days |
| Growth | ₹999 | 15 days |
| Business | ₹1,499 | 30 days |

Payment integration is not yet connected in this prototype.

**How small businesses benefit**
- Saves money compared with hiring an agency.
- Saves time on content creation and planning.
- Protects profit through margin-checked offers.
- Improves decisions by learning from recorded results.

## Competitor Comparison

| | GrowMate | Canva | Buffer / Hootsuite | Meta Business Suite |
|---|:---:|:---:|:---:|:---:|
| Built for small, non-expert owners | ✅ | ✅ | ⚠️ | ⚠️ |
| AI captions from business profile | ✅ | ⚠️ | ⚠️ | ⚠️ |
| Campaign suggestions by product & audience | ✅ | ❌ | ❌ | ⚠️ |
| Margin-safe discount checks | ✅ | ❌ | ❌ | ❌ |
| Customer segmentation | ✅ | ❌ | ❌ | ⚠️ |
| Improvement suggestions from results | ✅ | ❌ | ⚠️ | ⚠️ |
| India-focused (₹, WhatsApp) | ✅ | ⚠️ | ❌ | ⚠️ |

✅ strong · ⚠️ partial · ❌ not a focus. This is a qualitative, feature-level comparison; verify against current competitor offerings before presenting.

## Scalability & Roadmap

- **More businesses:** multi-tenant accounts with per-user data isolation.
- **More channels:** direct publishing and scheduling for Instagram, Facebook and WhatsApp Business.
- **More languages:** Hindi and regional languages for content generation.
- **Payments:** UPI / Razorpay subscription activation.
- **Deeper analytics:** richer charts, exportable reports and benchmarks.
- **Verticals:** templates for cafés, salons, retail and home bakers.

## Known Limitations

- Payments and subscription activation are not connected (prototype).
- Analytics reflect only manually recorded results.
- AI output should be reviewed by the owner before publishing.

---

**GrowMate AI: Marketing that grows with you.**