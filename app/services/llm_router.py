import re
import json
from typing import Any


class SimpleResponse:
    def __init__(self, structured: dict | None = None, text: str = ""):
        self.structured = structured
        self.text = text


class LLMRouter:
    """Lightweight, rule-based LLM router for local parsing in simple setups.

    This avoids requiring external LLM SDKs for small/demo projects.
    """

    async def ask(self, prompt: str, structured_schema: Any | None = None):
        # heuristics: destination, days, budget
        out: dict = {}
        m = re.search(r'trip to ([A-Za-z ]+)', prompt, re.I)
        if not m:
            m = re.search(r'to ([A-Z][a-z]+(?: [A-Z][a-z]+)*)', prompt)
        if m:
            out["destination"] = m.group(1).strip()

        days = re.search(r'(\d+)[- ]?day', prompt, re.I)
        if days:
            out["duration_days"] = int(days.group(1))

        budget = re.search(r'₹\s?([0-9,]+(?:\.\d+)?)', prompt) or re.search(r'([0-9,]+)\s?(?:inr|rs|rupees|usd)', prompt, re.I)
        if budget:
            b = budget.group(1).replace(',', '')
            try:
                out["budget"] = float(b)
                out["currency"] = "INR"
            except Exception:
                pass

        text = json.dumps(out)
        if structured_schema is not None:
            return SimpleResponse(structured=out, text=text)
        return SimpleResponse(structured=None, text=text)
