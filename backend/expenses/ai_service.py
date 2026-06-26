from __future__ import annotations

import os
from typing import Any

import requests

GEMINI_API_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent"


def build_fallback_insight(total_spend: float, by_category: list[dict[str, Any]]) -> dict[str, str]:
    if total_spend > 1000:
        return {
            "title": "Spending looks elevated",
            "summary": "Your recent activity suggests a higher-than-usual spend pattern. Review non-essential categories first and protect your savings target.",
            "insight_type": "budget",
        }
    top_category = by_category[0]["category__name"] if by_category else "general spending"
    return {
        "title": "Your budget is steady",
        "summary": f"Spending remains controlled. Keep monitoring {top_category} to preserve momentum.",
        "insight_type": "budget",
    }


def generate_financial_insight(total_spend: float, by_category: list[dict[str, Any]]) -> dict[str, str]:
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        return build_fallback_insight(total_spend, by_category)

    payload = {
        "contents": [
            {
                "parts": [
                    {
                        "text": (
                            "You are a pragmatic financial advisor. Analyze these expenses and give one short actionable insight. "
                            f"Total spend: {total_spend}. Categories: {by_category}. Return JSON with title, summary, insight_type."
                        )
                    }
                ]
            }
        ],
        "generationConfig": {"responseMimeType": "application/json"},
    }

    try:
        response = requests.post(
            f"{GEMINI_API_URL}?key={api_key}",
            json=payload,
            timeout=15,
        )
        response.raise_for_status()
        data = response.json()
        text = data["candidates"][0]["content"]["parts"][0]["text"]
        return {
            "title": "AI insight",
            "summary": text,
            "insight_type": "budget",
        }
    except Exception:
        return build_fallback_insight(total_spend, by_category)
