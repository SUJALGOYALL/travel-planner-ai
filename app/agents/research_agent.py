import re

from app.agents.base_agent import BaseAgent
from app.graph.state import TravelPlannerState
from app.prompts.research_prompt import RESEARCH_TEMPLATE
from app.models.agent_models import ResearchOutput
from app.utils.logger import logger


class ResearchAgent(BaseAgent):
    def __init__(self, llm_router, tools):
        super().__init__(llm_router)
        self.tools = tools

    def _extract_fallback_destination(self, text: str) -> str:
        text = (text or "").strip()
        if not text:
            return ""

        patterns = [
            (r"from\s+([A-Za-z ]+?)\s+to\s+([A-Za-z ]+?)(?:\s+(?:for|under|with|and|on|during|in)\b|$)", 2),
            (r"trip\s+to\s+([A-Za-z ]+?)(?:\s+(?:for|under|with|and|on|during|in)\b|$)", 1),
            (r"go\s+to\s+([A-Za-z ]+?)(?:\s+(?:for|under|with|and|on|during|in)\b|$)", 1),
            (r"\bto\s+([A-Z][a-z]+(?: [A-Z][a-z]+)*)", 1),
            (r"\bin\s+([A-Z][a-z]+(?: [A-Z][a-z]+)*)", 1),
        ]
        for pattern, index in patterns:
            m = re.search(pattern, text, re.I)
            if m:
                return m.group(index).strip()
        m = re.search(r"([A-Z][a-z]+(?: [A-Z][a-z]+)+)", text)
        if m:
            return m.group(1).strip()
        m = re.search(r"([A-Z][a-z]+)", text)
        return m.group(1).strip() if m else ""

    async def run(self, state: TravelPlannerState) -> TravelPlannerState:
        # sanitize destination before calling external APIs
        destination = state["intent_data"].get("destination")
        if not destination or any(token.lower() in str(destination).lower() for token in ["and", "options", "please"]):
            fallback_source = state["intent_data"].get("raw") or state.get("user_query", "")
            destination = self._extract_fallback_destination(fallback_source)

        # fetch weather (with internal fallback) and use wikipedia for overview
        weather = await self.tools.weather.get_current_weather(destination)
        # simplified attractions: rely on wikipedia overview or leave empty
        summary = await self.tools.wikipedia.get_destination_summary(destination)
        attractions = []
        # build cautious insights using available data
        first_sentence = summary.extract.split('.')[0] if summary.extract else "local highlights"
        insights = [f"{destination} is known for {first_sentence}.", "Best visited in the shoulder season."]
        state["research_data"] = {
            "destination_overview": summary.extract,
            "weather": weather.dict(),
            "attractions": [item if isinstance(item, dict) else getattr(item, 'dict', lambda: item)() for item in attractions],
            "local_insights": insights,
        }
        state["status"].append({"step": "research", "completed": True, "message": "Fetched destination insights and weather."})
        return state
