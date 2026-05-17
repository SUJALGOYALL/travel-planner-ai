from app.agents.base_agent import BaseAgent
from app.graph.state import TravelPlannerState
from app.models.agent_models import IntentOutput
from app.prompts.intent_prompt import INTENT_TEMPLATE
from app.utils.logger import logger
from typing import Dict, Any
import re


class IntentAgent(BaseAgent):
    def __init__(self, llm_router):
        super().__init__(llm_router)

    def _normalize_location(self, location: str) -> str:
        if not location:
            return ""
        cleaned = location.strip().strip('.,!?:;')
        blacklist = ["vegetarian", "vegetarian options", "vegan", "beaches", "options", "under", "budget", "trip", "and"]
        lowered = cleaned.lower()
        if any(re.search(rf"\b{re.escape(token)}\b", lowered) for token in blacklist):
            return ""
        return cleaned

    def _simple_validate_location(self, text: str) -> str:
        text = (text or "").strip()
        if not text:
            return ""

        patterns = [
            (r"from\s+([A-Za-z ]+?)\s+to\s+([A-Za-z ]+?)(?:\s+(?:for|under|with|and|on|during|in)\b|$)", 2),
            (r"trip\s+to\s+([A-Za-z ]+?)(?:\s+(?:for|under|with|and|on|during|in)\b|$)", 1),
            (r"([A-Z][a-z]+(?: [A-Z][a-z]+)*)\s+trip\b", 1),
            (r"go\s+to\s+([A-Za-z ]+?)(?:\s+(?:for|under|with|and|on|during|in)\b|$)", 1),
            (r"\bto\s+([A-Z][a-z]+(?: [A-Z][a-z]+)*)", 1),
            (r"\bin\s+([A-Z][a-z]+(?: [A-Z][a-z]+)*)", 1),
        ]

        for pattern, index in patterns:
            m = re.search(pattern, text, re.I)
            if m:
                candidate = m.group(index).strip()
                cleaned = self._normalize_location(candidate)
                if cleaned:
                    return cleaned

        m = re.search(r"([A-Z][a-z]+(?: [A-Z][a-z]+)+)", text)
        if m:
            return self._normalize_location(m.group(1))
        m = re.search(r"([A-Z][a-z]+)", text)
        return self._normalize_location(m.group(1)) if m else ""

    async def run(self, state: TravelPlannerState) -> TravelPlannerState:
        prompt = INTENT_TEMPLATE.format(query=state["user_query"])
        self.logger.debug("Intent prompt generated")

        # Define a simple expected structure for the intent
        structure: Dict[str, Any] = {
            "destination": "string",
            "duration_days": "integer",
            "budget": "number",
            "currency": "string",
            "travel_style": "string",
            "preferences": {"type": "object"},
        }

        try:
            response = await self.llm.ask(prompt, structured_schema=structure)
            parsed = None
            if hasattr(response, "structured"):
                parsed = response.structured
            if parsed is None:
                # try to parse free text as JSON
                try:
                    import json

                    parsed = json.loads(response.text)
                except Exception:
                    parsed = {}

            destination = self._normalize_location(parsed.get("destination", "")) or self._simple_validate_location(state["user_query"])
            duration = int(parsed.get("duration_days", 5))
            budget = float(parsed.get("budget", 0.0))
            currency = parsed.get("currency", "INR")
            travel_style = parsed.get("travel_style", "balanced")
            preferences = parsed.get("preferences", {})

            if not destination:
                destination = self._simple_validate_location(state["user_query"])
            if not isinstance(preferences, dict):
                preferences = {}

            state["intent_data"] = {
                "destination": destination,
                "duration_days": duration,
                "budget": budget,
                "currency": currency,
                "travel_style": travel_style,
                "preferences": preferences,
                "raw": parsed or {},
            }
            state["user_preferences"].update(preferences)
            state["status"].append({"step": "intent", "completed": True, "message": "Parsed intent and preferences."})
            return state
        except Exception as exc:
            self.logger.exception("IntentAgent failed: %s", exc)
            # safe fallback
            text = state.get("user_query", "")
            prefs = {}
            if "vegetarian" in text.lower():
                prefs["vegetarian"] = True
            preferences = prefs
            destination = self._simple_validate_location(text)
            state["intent_data"] = {
                "destination": destination,
                "duration_days": 5,
                "budget": 0.0,
                "currency": "INR",
                "travel_style": "balanced",
                "preferences": preferences,
                "raw": text,
            }
            state["user_preferences"].update(preferences)
            state["status"].append({"step": "intent", "completed": False, "message": f"Intent parsing failed: {exc}"})
            return state
